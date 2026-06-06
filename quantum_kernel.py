from constants import i, sqrt2, theta
import sympy as sp
from sympy import Matrix, eye, zeros
import tkinter as tk
from qiskit import QuantumCircuit

class QuantumKernel:
    def __init__(self, inner_window):
        self.win = inner_window

    def init_circuit(self):
        try:
            self.circuit = QuantumCircuit(self.num_qubits)
            self.current_step = 0
            self.steps = []
            self.formula_images = []
            self.formula_texts = []
            init_state_index = 0
            for i in range(self.num_qubits):
                init_state_index += self.init_state_vars[i].get() * (2**i)
            state_dim = 2**self.num_qubits
            self.state_vector = zeros(state_dim, 1)
            self.state_vector[init_state_index] = sp.Integer(1)
            if not self.use_symbolic:
                self.state_vector = self.state_vector.evalf()
            self.step_label.config(text="当前步骤：0")
            self.state_dim_label.config(text=f"状态向量维度：{self.state_vector.shape[0]}×1")
            init_state_str = "|"+"".join([str(self.init_state_vars[i].get())\
                                           for i in range(self.num_qubits)])+"⟩"
            log_msg = f"=== 初始化{self.num_qubits}\
                比特量子线路 ===\n初始量子态: {init_state_str} ({self.format_state()})\n\
                    状态向量维度: {self.state_vector.shape}\n\n"
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, log_msg)
            self.result_text.see(tk.END)
            self.full_log_text = log_msg
            self.formula_status.config(text="已初始化，共0步演化")
            self.root.after(10, self.request_redraw)
            self.root.after(50, self.render_formula)  # 延迟50ms避免卡顿
            self.update_qasm()

        except Exception as e:
            log_msg = f"初始化失败: {str(e)}\n详细错误信息: {repr(e)}\n"
            self.result_text.insert(tk.END, log_msg)
            self.result_text.see(tk.END)
            self.full_log_text += log_msg

    def format_state(self):
        dirac_terms = []
        n = self.num_qubits
        for i in range(self.state_vector.shape[0]):
            amp = self.state_vector[i]
            if sp.simplify(amp).is_zero:
                continue
            bits = bin(i)[2:].zfill(n)
            ket = rf"|{bits}\rangle"
            amp_sym = sp.expand(amp)
            if amp_sym.is_Add:
                amp_latex = self.sympy_to_matplotlib(amp_sym)
                amp_latex = r"\left(" + amp_latex + r"\right)"
            else:
                amp_latex = self.sympy_to_matplotlib(amp_sym)
            if amp_latex == "1":
                term = ket
            elif amp_latex == "-1":
                term = f"-{ket}"
            else:
                term = f"{amp_latex}{ket}"
            dirac_terms.append(term)
        if not dirac_terms:
            return "0"
        full_expr = " + ".join(dirac_terms).replace("+ -", "- ")
        return full_expr

    def remove_global_phase(self):
        vec = self.state_vector
        non_zero_amps = [amp for amp in vec if not sp.simplify(amp).is_zero]
        if len(non_zero_amps) == 0:
            return
        if len(non_zero_amps) == 1:
            return
        ref_amp = non_zero_amps[0]
        if not ref_amp.has(sp.Symbol, sp.Function, sp.sin, sp.cos):
            try:
                ref_mag = sp.sqrt(sp.simplify(ref_amp * sp.conjugate(ref_amp)))
                ref_phase = ref_amp / ref_mag if ref_mag != 0 else 1
                all_same_phase = True
                for amp in non_zero_amps[1:]:
                    amp_mag = sp.sqrt(sp.simplify(amp * sp.conjugate(amp)))
                    amp_phase = amp / amp_mag if amp_mag != 0 else 1
                    if not sp.simplify(amp_phase / ref_phase) == 1:
                        all_same_phase = False
                        break
                if all_same_phase:
                    self.state_vector = vec / ref_phase
            except:
                pass

    def pow_to_exp(self, expr):
        from sympy import exp, I, pi
        return expr.replace(lambda x: x.is_Pow and\
                             x.base == -1,lambda p: exp(I * pi * p.exp))

    def sympy_to_matplotlib(self, expr):
        expr = self.pow_to_exp(expr)
        expr = sp.expand(expr)
        latex_str = sp.latex(expr, mode='plain')
        latex_str = latex_str.replace(r'\mathrm{i}', 'i')
        latex_str = latex_str.replace(r'\imath', 'i')
        latex_str = latex_str.replace(r'\jmath', 'i')
        latex_str = latex_str.replace(r'(-1)^{\frac{1}{4}}', r'e^{i\frac{\pi}{4}}')
        latex_str = latex_str.replace(r'(-1)^{1/4}', r'e^{i\pi/4}')
        latex_str = latex_str.replace(r'(-1)^{\frac{3}{4}}', r'e^{i\frac{3\pi}{4}}')
        latex_str = latex_str.replace(r'(-1)^{3/4}', r'e^{i3\pi/4}')
        return latex_str

    def sanitize_latex(self, latex_str):
        if latex_str is None:
            return ""
        s = str(latex_str)
        s = s.replace(r'\left', '')
        s = s.replace(r'\right', '')
        s = s.replace(r'\displaystyle', '')
        s = s.replace(r'\begin{pmatrix}', r'\begin{array}{cc}')
        s = s.replace(r'\end{pmatrix}', r'\end{array}')
        s = s.replace(r'\begin{bmatrix}', r'\begin{array}{cc}')
        s = s.replace(r'\end{bmatrix}', r'\end{array}')
        s = s.replace(r'\mathrm{i}', 'i')
        s = s.replace("⟩", r"\rangle")
        s = s.replace("⟨", r"\langle")
        s = s.replace("Φ", r"\Phi")
        s = s.replace("√", r"\sqrt")
        return s

    def get_matrix_symbolic(self, gate_name, angle_sym=None):
        def defaultAngle():
            nonlocal angle_sym
            if angle_sym is None:
                return theta
            return angle_sym

        def hMatrix():
            return Matrix([[1/sqrt2, 1/sqrt2],[1/sqrt2, -1/sqrt2]])
        def xMatrix():
            return Matrix([[0, 1], [1, 0]])
        def yMatrix():
            return Matrix([[0, -i], [i, 0]])
        def zMatrix():
            return Matrix([[1, 0], [0, -1]])
        def sMatrix():
            return Matrix([[1, 0], [0, i]])
        def tMatrix():
            return Matrix([[1, 0], [0, sp.exp(i*sp.pi/4, evaluate=False)]])
        def rxMatrix():
            ang = defaultAngle()
            c = sp.cos(ang/2)
            s = sp.sin(ang/2)
            return Matrix([[c, -i*s], [-i*s, c]])
        def ryMatrix():
            ang = defaultAngle()
            c = sp.cos(ang/2)
            s = sp.sin(ang/2)
            return Matrix([[c, -s], [s, c]])
        def rzMatrix():
            ang = defaultAngle()
            e1 = sp.exp(-i*ang/2)
            e2 = sp.exp(i*ang/2)
            return Matrix([[e1, 0], [0, e2]])

        gateMap = {
            "H": hMatrix,
            "X": xMatrix,
            "Y": yMatrix,
            "Z": zMatrix,
            "S": sMatrix,
            "T": tMatrix,
            "RX": rxMatrix,
            "RY": ryMatrix,
            "RZ": rzMatrix
        }
        
        if gate_name in gateMap:
            return gateMap[gate_name]()
        return eye(2)

    def get_gate_matrix(self, gate_str, target, ctrl1=None, ctrl2=None, angle_sym=None):
        full_size = 2 ** self.num_qubits
        full_matrix = zeros(full_size, full_size)
        raw = gate_str
        
        def getBits(index):
            return bin(index)[2:].zfill(self.num_qubits)[::-1]
        
        def handleSingleGate():
            U = self.get_matrix_symbolic(base_gate_name, angle_sym)
            for i in range(full_size):
                for j in range(full_size):
                    i_bits = getBits(i)
                    j_bits = getBits(j)
                    match_all = True
                    for qubit in range(self.num_qubits):
                        if qubit != target and i_bits[qubit] != j_bits[qubit]:
                            match_all = False
                            break
                    if match_all:
                        target_i = int(i_bits[target])
                        target_j = int(j_bits[target])
                        full_matrix[i, j] = U[target_i, target_j]

        def handleCNOT():
            mat = zeros(full_size, full_size)
            for i in range(full_size):
                bits = getBits(i)
                if bits[ctrl1] == '1':
                    bits_list = list(bits)
                    bits_list[target] = '1' if bits_list[target] == '0' else '0'
                    new_bits = ''.join(bits_list)
                    new_i = int(new_bits[::-1], 2)
                    mat[i, new_i] = 1
                else:
                    mat[i, i] = 1
            return mat

        def handleCY():
            mat = zeros(full_size, full_size)
            for i in range(full_size):
                bits = getBits(i)
                if bits[ctrl1] == '1':
                    bits_list = list(bits)
                    target_bit = bits_list[target]
                    if target_bit == '0':
                        bits_list[target] = '1'
                        new_bits = ''.join(bits_list)
                        new_i = int(new_bits[::-1], 2)
                        mat[i, new_i] = sp.I
                    else:
                        bits_list[target] = '0'
                        new_bits = ''.join(bits_list)
                        new_i = int(new_bits[::-1], 2)
                        mat[i, new_i] = -sp.I
                else:
                    mat[i, i] = 1
            return mat

        def handleCZ():
            mat = zeros(full_size, full_size)
            for i in range(full_size):
                bits = getBits(i)
                if bits[ctrl1] == '1' and bits[target] == '1':
                    mat[i, i] = -1
                else:
                    mat[i, i] = 1
            return mat

        def handleSWAP():
            mat = zeros(full_size, full_size)
            for i in range(full_size):
                bits = getBits(i)
                bits_list = list(bits)
                bits_list[ctrl1], bits_list[target] = \
                    bits_list[target], bits_list[ctrl1]
                new_bits = ''.join(bits_list)
                new_i = int(new_bits[::-1], 2)
                mat[i, new_i] = 1
            return mat

        def handleCCX():
            mat = zeros(full_size, full_size)
            for i in range(full_size):
                bits = getBits(i)
                if bits[ctrl1] == '1' and bits[ctrl2] == '1':
                    bits_list = list(bits)
                    bits_list[target] = '1' if bits_list[target] == '0' else '0'
                    new_bits = ''.join(bits_list)
                    new_i = int(new_bits[::-1], 2)
                    mat[i, new_i] = 1
                else:
                    mat[i, i] = 1
            return mat

        def handleCRGate():
            base_matrix = self.get_matrix_symbolic(base_gate_name, angle_sym)
            for i in range(full_size):
                bits_str = getBits(i)
                bits_list = list(bits_str)
                if bits_list[ctrl1] == '0':
                    full_matrix[i, i] = 1
                else:
                    target_bit_value = int(bits_list[target])
                    for new_target_bit in [0, 1]:
                        new_bits_list = bits_list.copy()
                        new_bits_list[target] = str(new_target_bit)
                        new_bits_str = ''.join(new_bits_list)[::-1]
                        j = int(new_bits_str, 2)
                        full_matrix[j, i] = base_matrix[new_target_bit, target_bit_value]

        def handleCU1():
            mat = eye(full_size)
            for i in range(full_size):
                bits = getBits(i)
                if bits[ctrl1] == '1' and bits[target] == '1':
                    mat[i, i] = sp.exp(sp.I * angle_sym)
            return mat

        if raw.startswith("CR"):
            base_gate_name = raw[1:]
        else:
            base_gate_name = raw.replace("CR", "").replace("Toffoli(CCX)", "CCX")

        gateDispatcher = {
            "H": handleSingleGate,
            "X": handleSingleGate,
            "Y": handleSingleGate,
            "Z": handleSingleGate,
            "S": handleSingleGate,
            "T": handleSingleGate,
            "RX": handleSingleGate,
            "RY": handleSingleGate,
            "RZ": handleSingleGate,
            "CNOT": handleCNOT,
            "CY": handleCY,
            "CZ": handleCZ,
            "SWAP": handleSWAP,
            "CCX": handleCCX,
            "CU1": handleCU1
        }

        if base_gate_name in gateDispatcher and not gate_str.startswith("CR"):
            if base_gate_name in ["CNOT","CY","CZ","SWAP","CCX","CU1"]:
                full_matrix = gateDispatcher[base_gate_name]()
            else:
                gateDispatcher[base_gate_name]()
        elif base_gate_name in ["RX","RY","RZ"] and gate_str.startswith("CR"):
            handleCRGate()
        else:
            full_matrix = eye(full_size)

        log_msg = f"门矩阵维度: {full_matrix.shape}, 期望维度: ({full_size}, {full_size})\n"
        self.result_text.insert(tk.END, log_msg)
        self.full_log_text += log_msg

        return full_matrix

    def reset_step(self, step_num):
        def calcInitIndex():
            total = 0
            for i in range(self.num_qubits):
                total += self.init_state_vars[i].get() * (2**i)
            return total

        def applyGateStep(idx):
            gate_matrix = self.steps[idx]["matrix"]
            if gate_matrix.shape[1] == self.state_vector.shape[0]:
                self.state_vector = gate_matrix * self.state_vector
            else:
                raise ValueError(f"重置步骤{i}时维度不匹配：\
                    门矩阵{gate_matrix.shape} × 状态向量{self.state_vector.shape}")

        init_state_index = calcInitIndex()
        state_dim = 2**self.num_qubits
        self.state_vector = zeros(state_dim, 1)
        self.state_vector[init_state_index] = sp.Integer(1)
        
        current = 0
        while current < step_num:
            if current < len(self.steps):
                applyGateStep(current)
            current += 1

    def bell_state(self):
        def checkQubitCount():
            return self.num_qubits == 2

        def getAmplitudeList():
            vector = self.state_vector
            amp_list = []
            for index in range(4):
                amp_value = vector[index, 0]
                amp_list.append(amp_value)
            return amp_list

        def filterNonZeroAmplitudes(amp_list):
            non_zero_pair = []
            for idx, amp in enumerate(amp_list):
                if amp != 0:
                    non_zero_pair.append((idx, amp))
            return non_zero_pair

        def validateNonZeroCount(non_zero_list):
            return len(non_zero_list) == 2

        def validateAmplitudeMagnitude(amp1, amp2):
            magnitude1 = sp.Abs(amp1)
            magnitude2 = sp.Abs(amp2)
            compare_result = sp.simplify(magnitude1 - magnitude2)
            return compare_result == 0

        def getPhaseSign(amp1, amp2):
            phase_ratio = sp.simplify(amp1 / amp2)
            if phase_ratio == 1:
                return "+"
            elif phase_ratio == -1:
                return "-"
            else:
                return None

        def validateBellStatePair(idx1, idx2):
            sorted_indices = tuple(sorted([idx1, idx2]))
            bell_state_mapping = {(0, 3): "Φ", (1, 2): "Ψ"}
            if sorted_indices in bell_state_mapping:
                return bell_state_mapping[sorted_indices]
            return None

        if not checkQubitCount():
            return None

        amplitude_data = getAmplitudeList()
        non_zero_data = filterNonZeroAmplitudes(amplitude_data)
        
        if not validateNonZeroCount(non_zero_data):
            return None
        
        index1, amp1 = non_zero_data[0]
        index2, amp2 = non_zero_data[1]
        
        if not validateAmplitudeMagnitude(amp1, amp2):
            return None
        
        phase_symbol = getPhaseSign(amp1, amp2)
        if phase_symbol is None:
            return None
        
        bell_type = validateBellStatePair(index1, index2)
        if bell_type is None:
            return None
        
        final_result = rf"\left|{bell_type}^{{{phase_symbol}}}\right\rangle"
        return final_result
    
    def gate_addition(self):
        if not self.validateCircuitInitialized():
            return
        try:
            gate_name, angle_sym, target, ctrl1, ctrl2 = self.parseGateParameters()
            if not self.validateGateParameters(gate_name, target, ctrl1, ctrl2):
                return
            
            self.executeQuantumGate(gate_name, target, ctrl1, ctrl2)
            full_matrix = self.get_gate_matrix(gate_name, target, ctrl1, ctrl2, angle_sym)
            if not self.use_symbolic:
                full_matrix = full_matrix.evalf()
            
            self.steps.append({
                "gate": gate_name,
                "target": target,
                "ctrl1": ctrl1,
                "ctrl2": ctrl2,
                "angle_sym": angle_sym,
                "matrix": full_matrix
            })
            
            self.updateCircuitState(gate_name, target, ctrl1, ctrl2, angle_sym)
        except Exception as e:
            log_msg = f"添加量子门失败: {str(e)}\n"
            self.result_text.insert(tk.END, log_msg)
            self.full_log_text += log_msg