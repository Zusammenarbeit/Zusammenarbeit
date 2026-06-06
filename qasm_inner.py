import tkinter as tk
from tkinter import messagebox, filedialog
from qiskit.circuit import QuantumCircuit
import scipy as sp

try:
    from qiskit import qasm2
    HAS_QASM2 = True
except ImportError:
    HAS_QASM2 = False
try:
    from qiskit import qasm3
    HAS_QASM3 = True
except ImportError:
    HAS_QASM3 = False

class QasmManager:
    def __init__(self, inner_window):
        self.win = inner_window

    def update_qasm(self):
        if self.win.circuit is None:
            self.win.qasm_script = ""
        else:
            try:
                if HAS_QASM3:
                    base_qasm = qasm3.dumps(self.win.circuit)
                elif HAS_QASM2:
                    base_qasm = qasm2.dumps(self.win.circuit)
                else:
                    base_qasm = self.win.circuit.qasm()
                lines = base_qasm.splitlines()
                gate_lines = [i for i, line in enumerate(lines) if line.strip() and not line.startswith(('OPENQASM', 'include', 'qreg', 'creg'))]
                n = min(len(gate_lines), len(self.win.steps))
                for j in range(n):
                    step = self.win.steps[j]
                    if "R" in step["gate"] and step.get("angle_sym") is not None:
                        line_idx = gate_lines[j]
                        lines[line_idx] += f"  // sym: {step['angle_sym']}"
                self.win.qasm_script = "\n".join(lines)
            except Exception as e:
                self.win.qasm_script = f"// 生成 QASM 失败: {e}"
        self.win.qasm_text.config(state=tk.NORMAL)
        self.win.qasm_text.delete(1.0, tk.END)
        self.win.qasm_text.insert(tk.END, self.win.qasm_script)
        self.win.qasm_text.config(state=tk.DISABLED if self.win.qasm_readonly_var.get() else tk.NORMAL)

    def copy_qasm(self):
        if self.win.qasm_script:
            self.win.clipboard_clear()
            self.win.clipboard_append(self.win.qasm_script)
            messagebox.showinfo("成功", "QASM 已复制到剪贴板")
        else:
            messagebox.showwarning("提示", "无 QASM 内容可复制")

    def run_qasm(self):
        if not self.win.qasm_readonly_var.get():
            qasm_content = self.win.qasm_text.get(1.0, tk.END).strip()
            if not qasm_content:
                messagebox.showwarning("提示", "QASM 内容为空")
                return
            try:
                if HAS_QASM3:
                    new_circuit = qasm3.loads(qasm_content)
                elif HAS_QASM2:
                    new_circuit = qasm2.loads(qasm_content)
                else:
                    new_circuit = QuantumCircuit.from_qasm_str(qasm_content)
                self.win.circuit = new_circuit
                self.win.num_qubits = new_circuit.num_qubits
                self.win.qubit_spinbox.delete(0, tk.END)
                self.win.qubit_spinbox.insert(0, str(self.win.num_qubits))
                self.win.qubit_num_update()
                self.win.reset_simulation()

                log_msg = f"手动运行 QASM 更新线路成功，新比特数：{self.win.num_qubits}\n"
                self.win.result_text.insert(tk.END, log_msg)
                self.win.full_log_text += log_msg
                self.update_qasm()
                self.win.request_redraw()
            except Exception as e:
                messagebox.showerror("错误", f"运行 QASM 失败：{str(e)}")
        else:
            messagebox.showwarning("提示", "当前为只读模式，无法运行编辑内容")

    def toggle_qasm_readonly(self):
        if self.win.qasm_readonly_var.get():
            self.win.qasm_text.config(state=tk.DISABLED)
        else:
            self.win.qasm_text.config(state=tk.NORMAL)

    def import_qasm(self, filepath=None):
        if filepath is None:
            filepath = filedialog.askopenfilename(
                title="选择 QASM 文件",
                filetypes=[("QASM files", "*.qasm"), ("All files", "*.*")]
            )
        if not filepath:
            return

        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                qasm_content = f.read()
            if HAS_QASM3:
                new_circuit = qasm3.loads(qasm_content)
            elif HAS_QASM2:
                new_circuit = qasm2.loads(qasm_content)
            else:
                new_circuit = QuantumCircuit.from_qasm_str(qasm_content)
            self.win.circuit = new_circuit
            self.win.num_qubits = new_circuit.num_qubits
            self.win.qubit_spinbox.delete(0, tk.END)
            self.win.qubit_spinbox.insert(0, str(self.win.num_qubits))
            self.win.qubit_num_update()
            self.win.reset_simulation()

            log_msg = f"从文件导入线路：{filepath}\n比特数：{self.win.num_qubits}\n"
            self.win.result_text.insert(tk.END, log_msg)
            self.win.full_log_text += log_msg
            self.update_qasm()
            self.win.request_redraw()
            self.win.filepath = filepath
        except Exception as e:
            messagebox.showerror("导入失败", f"无法导入 QASM 文件：{str(e)}")

    def export_qasm(self):
        if self.win.circuit is None:
            messagebox.showwarning("提示", "当前无线路可导出")
            return

        filepath = filedialog.asksaveasfilename(
            title="导出 QASM",
            defaultextension=".qasm",
            initialfile=f"quantum_circuit_{self.win.num_qubits}q.qasm",
            filetypes=[("QASM files", "*.qasm"), ("All files", "*.*")]
        )
        if not filepath:
            return

        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(self.win.qasm_script)
            messagebox.showinfo("成功", f"QASM 已导出至：\n{filepath}")
            self.win.filepath = filepath
            self.win.modified = False
            if self.win.main_app:
                self.win.main_app.update_tab_title(self.win.tab_frame, False)
        except Exception as e:
            messagebox.showerror("导出失败", str(e))

    def parseAngleSymbol(self, idx, angle_strings, gate):
        angle_sym = None
        if angle_strings is not None and idx < len(angle_strings) \
            and angle_strings[idx] is not None:
            try:
                angle_sym = self.angle_expression(angle_strings[idx])
            except Exception as e:
                print(f"解析角度字符串失败: {angle_strings[idx]}, 错误: {e}")
        if angle_sym is None and hasattr(gate, 'params') and len(gate.params) > 0:
            try:
                angle_val = float(gate.params[0])
                angle_sym = sp.Float(angle_val)
            except:
                angle_sym = sp.Float(0.0)
        return angle_sym

    def getQubitIndex(self, qubit):
        return self.circuit.find_bit(qubit).index

    def processGateByType(self, gate_name, qargs, angle_sym):
        gate_dispatcher = {
            'H': lambda: self.processSingleQubitGate(qargs, 'H'),
            'X': lambda: self.processSingleQubitGate(qargs, 'X'),
            'Y': lambda: self.processSingleQubitGate(qargs, 'Y'),
            'Z': lambda: self.processSingleQubitGate(qargs, 'Z'),
            'S': lambda: self.processSingleQubitGate(qargs, 'S'),
            'T': lambda: self.processSingleQubitGate(qargs, 'T'),
            'RX': lambda: self.processRotationGate(qargs, 'RX', angle_sym),
            'RY': lambda: self.processRotationGate(qargs, 'RY', angle_sym),
            'RZ': lambda: self.processRotationGate(qargs, 'RZ', angle_sym),
            'CX': lambda: self.processControlGate(qargs, 'CNOT'),
            'CNOT': lambda: self.processControlGate(qargs, 'CNOT'),
            'CY': lambda: self.processControlGate(qargs, 'CY'),
            'CZ': lambda: self.processControlGate(qargs, 'CZ'),
            'SWAP': lambda: self.processControlGate(qargs, 'SWAP'),
            'CRX': lambda: self.processControlledRotation(qargs, 'CRX', angle_sym),
            'CRY': lambda: self.processControlledRotation(qargs, 'CRY', angle_sym),
            'CRZ': lambda: self.processControlledRotation(qargs, 'CRZ', angle_sym),
            'CP': lambda: self.processControlledRotation(qargs, 'CU1', angle_sym),
            'CU1': lambda: self.processControlledRotation(qargs, 'CU1', angle_sym),
            'CCX': lambda: self.processToffoliGate(qargs),
            'TOFFOLI': lambda: self.processToffoliGate(qargs),
        }
        if gate_name not in gate_dispatcher:
            log_msg = f"导入时遇到不支持的门: {gate_name}，已跳过\n"
            self.result_text.insert(tk.END, log_msg)
            self.full_log_text += log_msg
            return None
        return gate_dispatcher[gate_name]()

    def processSingleQubitGate(self, qargs, gate_str):
        if len(qargs) != 1:
            return None
        target = self.getQubitIndex(qargs[0])
        return (gate_str, target, None, None, None)

    def processRotationGate(self, qargs, gate_name, angle_sym):
        if len(qargs) != 1:
            return None
        target = self.getQubitIndex(qargs[0])
        gate_str = f"{gate_name}(自定义)"
        return (gate_str, target, None, None, angle_sym)

    def processControlGate(self, qargs, gate_str):
        if len(qargs) != 2:
            return None
        ctrl1 = self.getQubitIndex(qargs[0])
        target = self.getQubitIndex(qargs[1])
        return (gate_str, target, ctrl1, None, None)

    def processControlledRotation(self, qargs, gate_name, angle_sym):
        if len(qargs) != 2:
            return None
        ctrl1 = self.getQubitIndex(qargs[0])
        target = self.getQubitIndex(qargs[1])
        gate_str = f"{gate_name}(自定义)" if gate_name != 'CU1' else "CU1(自定义)"
        return (gate_str, target, ctrl1, None, angle_sym)

    def processToffoliGate(self, qargs):
        if len(qargs) != 3:
            return None
        ctrl1 = self.getQubitIndex(qargs[0])
        ctrl2 = self.getQubitIndex(qargs[1])
        target = self.getQubitIndex(qargs[2])
        return ("Toffoli(CCX)", target, ctrl1, ctrl2, None)

    def addGateToSteps(self, gate_str, target, ctrl1, ctrl2, angle_sym):
        try:
            full_matrix = self.get_gate_matrix(gate_str, target, ctrl1, ctrl2, angle_sym)
            if not self.use_symbolic:
                full_matrix = full_matrix.evalf()
            self.steps.append({
                "gate": gate_str,
                "target": target,
                "ctrl1": ctrl1,
                "ctrl2": ctrl2,
                "angle_sym": angle_sym,
                "matrix": full_matrix
            })
        except Exception as e:
            log_msg = f"重建门 {gate_str} 的矩阵失败: {e}\n"
            self.result_text.insert(tk.END, log_msg)
            self.full_log_text += log_msg

    def get_default_save_info(self):
        import os
        if self.filepath:
            initial_dir = os.path.dirname(self.filepath)
            default_name = os.path.splitext(os.path.basename(self.filepath))[0]
            return default_name, initial_dir
        default_name = "线路"
        initial_dir = None
        if self.main_app and self.tab_frame:
            try:
                title = self.main_app.notebook.tab(self.tab_frame, "text")
                if title:
                    default_name = title
            except Exception:
                pass
        if default_name.endswith("*"):
            default_name = default_name[:-1]
        for ch in r'\/:*?"<>|':
            default_name = default_name.replace(ch, "_")
        return default_name, initial_dir
    
    def update_gate_list(self):
        category = self.gate_category_var.get()
        self.gate_combo.config(values=self.gate_categories[category])
        self.gate_var.set(self.gate_categories[category][0])
        self.angle_input()