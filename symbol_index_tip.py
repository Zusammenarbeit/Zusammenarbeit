import scipy as sp
import tkinter as tk
from tkinter import ttk, messagebox

class SymbolIndexTip:
    def __init__(self):
        self.angle_expression = sp.sympify  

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
    
    def angle_input(self):
        gate = self.gate_var.get()
        if "R" in gate:
            self.angle_frame.pack()
        else:
            self.angle_frame.pack_forget() 
        if gate == "Toffoli(CCX)":
            self.ctrl2_frame.pack()
        else:
            self.ctrl2_frame.pack_forget()

    def create_symbol(self, name):
        if name not in self.angle_symbols:
            self.angle_symbols[name] = sp.Symbol(name, real=True)
        return self.angle_symbols[name]

    def toggle_symbol(self):
        new_mode = self.symbolic_var.get()
        old_mode = self.use_symbolic
        if new_mode == old_mode:
            return
        if new_mode is False:
            if self.state_vector.free_symbols:
                messagebox.showwarning(
                    "无法切换",
                    "当前量子态包含未赋值的符号变量，无法转换为数值模式。\
                        \n请先重置或继续使用符号计算。"
                )
                self.symbolic_var.set(True)
                return
            if not messagebox.askyesno("确认切换",
                                        "切换至数值计算将不能再转回符号计算。\
                                            \n确定要继续吗？"):
                self.symbolic_var.set(True)
                return
            self.state_vector = self.state_vector.evalf()
            self.use_symbolic = False
            self.symbolic_label.config(text="符号计算：已禁用")
            log_msg = "已切换到数值计算模式\n"
            self.result_text.insert(tk.END, log_msg)
            self.full_log_text += log_msg

        else:
            if not messagebox.askyesno("确认切换",
                                       "切换回符号计算需要重置推演（回到初始态）。\n\
                                       确定要重置并切换吗？"):
                self.symbolic_var.set(False)
                return
            self.use_symbolic = True
            self.symbolic_label.config(text="符号计算：已启用")
            self.reset_simulation()
            log_msg = "已切换到符号计算模式，线路已重置\n"
            self.result_text.insert(tk.END, log_msg)
            self.full_log_text += log_msg

    def show_tooltip(self, widget, text):
        if self.tooltip:
            self.tooltip.destroy()
        x = widget.winfo_rootx() + widget.winfo_width() + 5
        y = widget.winfo_rooty()
        self.tooltip = tk.Toplevel(self.root)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{x}+{y}")
        label = ttk.Label(self.tooltip, text=text, background="#ffffe0",\
                           relief=tk.SOLID, borderwidth=1)
        label.pack(padx=2, pady=2)

    def hide_tooltip(self):
        if self.tooltip:
            self.tooltip.destroy()
            self.tooltip = None