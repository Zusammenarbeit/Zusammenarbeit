from tkinter import messagebox
import tkinter as tk
import sympy as sp

class GateParameterManager:
    def __init__(self):
        self.angle_symbols = {}

    def parse_angles(self, qasm_str):
        lines = qasm_str.splitlines()
        angles = []
        for line in lines:
            stripped = line.strip()
            if stripped.startswith(('OPENQASM', 'include', 'qreg', 'creg')) \
                or stripped == '':
                continue
            comment_idx = line.find('//')
            if comment_idx != -1:
                comment = line[comment_idx+2:].strip()
                if comment.startswith('sym:'):
                    sym_str = comment[4:].strip()
                    angles.append(sym_str)
                else:
                    angles.append(None)
            else:
                angles.append(None)
        return angles

    def angle_symbolic(self, angle_str):
        if not angle_str.strip():
            messagebox.showerror("输入错误", "角度不能为空！")
            return None
        try:
            angle_sym = self.angle_expression(angle_str)
            if not self.use_symbolic and angle_sym.free_symbols:
                messagebox.showerror("输入错误", "当前为数值计算模式")
                return None
            log_msg = f"角度解析结果（符号形式）: {sp.latex(angle_sym)}\n"
            self.result_text.insert(tk.END, log_msg)
            self.full_log_text += log_msg
            return angle_sym
        except Exception as e:
            messagebox.showerror("输入错误", f"角度解析失败：{str(e)}\n\
                                 支持格式：θ、sin(π/3)、cos(θ)、√2/2等")
            return None

    def angle_expression(self, expr_str):
        local_dict = {
            "pi": sp.pi,
            "π": sp.pi
        }
        tokens = set()
        current = ""
        for ch in expr_str:
            if ch.isalpha():
                current += ch
            else:
                if current:
                    tokens.add(current)
                    current = ""
        if current:
            tokens.add(current)
        for token in tokens:
            if token not in local_dict and not token.isnumeric():
                local_dict[token] = self.create_symbol(token)
        try:
            return sp.sympify(expr_str, locals=local_dict)
        except:
            return sp.Symbol(expr_str, real=True)
        
    def validateCircuitInitialized(self):
        if self.circuit is None:
            log_msg = "请先点击“初始化线路”！\n"
            self.result_text.insert(tk.END, log_msg)
            self.full_log_text += log_msg
            return False
        return True

    def parseGateParameters(self):
        gate_name = self.gate_var.get()
        angle_sym = None
        if "R" in gate_name:
            angle_str = self.angle_entry.get().strip()
            angle_sym = self.angle_symbolic(angle_str)
        target = int(self.target_spinbox.get())
        ctrl1 = None
        if gate_name not in self.gate_categories["单比特门"]:
            ctrl1 = int(self.ctrl1_spinbox.get())
        ctrl2 = None
        if gate_name == "Toffoli(CCX)":
            ctrl2 = int(self.ctrl2_spinbox.get())
        return gate_name, angle_sym, target, ctrl1, ctrl2

    def validateGateParameters(self, gate_name, target, ctrl1, ctrl2):
        max_bit = self.num_qubits - 1
        if target < 0 or target >= self.num_qubits:
            log_msg = f"目标比特超出范围！0-{max_bit}\n"
            self.result_text.insert(tk.END, log_msg)
            self.full_log_text += log_msg
            return False

        if gate_name in self.gate_categories["双比特门"]:
            if self.num_qubits < 2:
                log_msg = "双比特门需要至少2个量子比特！\n"
                self.result_text.insert(tk.END, log_msg)
                self.full_log_text += log_msg
                return False
            if ctrl1 < 0 or ctrl1 >= self.num_qubits:
                log_msg = f"控制比特1超出范围！0-{max_bit}\n"
                self.result_text.insert(tk.END, log_msg)
                self.full_log_text += log_msg
                return False
            if ctrl1 == target:
                log_msg = "控制比特和目标比特不能相同！\n"
                self.result_text.insert(tk.END, log_msg)
                self.full_log_text += log_msg
                return False

        if gate_name == "Toffoli(CCX)":
            if self.num_qubits < 3:
                log_msg = "Toffoli门需要至少3个量子比特！\n"
                self.result_text.insert(tk.END, log_msg)
                self.full_log_text += log_msg
                return False
            if ctrl2 < 0 or ctrl2 >= self.num_qubits:
                log_msg = f"控制比特2超出范围！0-{max_bit}\n"
                self.result_text.insert(tk.END, log_msg)
                self.full_log_text += log_msg
                return False
            if ctrl1 == ctrl2 or ctrl1 == target or ctrl2 == target:
                log_msg = "Toffoli门的三个比特不能重复！\n"
                self.result_text.insert(tk.END, log_msg)
                self.full_log_text += log_msg
                return False
        return True

    def executeQuantumGate(self, gate_name, target, ctrl1, ctrl2):
        gateDispatcher = {
            "H": lambda: self.circuit.h(target),
            "X": lambda: self.circuit.x(target),
            "Y": lambda: self.circuit.y(target),
            "Z": lambda: self.circuit.z(target),
            "S": lambda: self.circuit.s(target),
            "T": lambda: self.circuit.t(target),
            "RX": lambda: self.circuit.rx(0, target),
            "RY": lambda: self.circuit.ry(0, target),
            "RZ": lambda: self.circuit.rz(0, target),
            "CNOT": lambda: self.circuit.cx(ctrl1, target),
            "CY": lambda: self.circuit.cy(ctrl1, target),
            "CZ": lambda: self.circuit.cz(ctrl1, target),
            "SWAP": lambda: self.circuit.swap(ctrl1, target),
            "CRX": lambda: self.circuit.crx(0, ctrl1, target),
            "CRY": lambda: self.circuit.cry(0, ctrl1, target),
            "CRZ": lambda: self.circuit.crz(0, ctrl1, target),
            "CU1": lambda: self.circuit.cp(0, ctrl1, target),
            "Toffoli(CCX)": lambda: self.circuit.ccx(ctrl1, ctrl2, target)
        }
        if gate_name in gateDispatcher:
            gateDispatcher[gate_name]()

    def buildGateLogInfo(self, gate_name, target, ctrl1, ctrl2, angle_sym):
        ctrl_info = ""
        if ctrl1 is not None:
            ctrl_info += f"（控制比特1: {ctrl1}"
            if ctrl2 is not None:
                ctrl_info += f"，控制比特2: {ctrl2}"
            ctrl_info += "）"
        if angle_sym is not None:
            ctrl_info += f"，角度: {sp.latex(angle_sym)}"
        return f"已添加 {gate_name} 门到比特 {target} {ctrl_info}\n"

    def updateCircuitState(self, gate_name, target, ctrl1, ctrl2, angle_sym):
        log_msg = self.buildGateLogInfo(gate_name, target, ctrl1, ctrl2, angle_sym)
        self.result_text.insert(tk.END, log_msg)
        self.full_log_text += log_msg
        self.formula_status.config(text=f"已初始化，共{len(self.steps)}步演化")
        self.request_redraw()
        self.update_qasm()
        self.set_modified(True)

    def set_angle(self, angle_str):
        self.angle_entry.delete(0, tk.END)
        self.angle_entry.insert(0, angle_str)