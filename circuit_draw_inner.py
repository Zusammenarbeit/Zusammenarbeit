import threading
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import matplotlib.pyplot as plt
from qiskit import QuantumCircuit
from qiskit.visualization import circuit_drawer
from PIL import Image, ImageTk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class CircuitDrawer:
    def __init__(self, inner_window):
        self.win = inner_window
        self.circuit_scale = 0.75
        self.redraw_job = None
        self.is_closing = False

    def open_circuit(self):
        if self.circuit is None:
            messagebox.showinfo("提示", "当前无线路可显示")
            return
        win = tk.Toplevel(self.root)
        win.title(f"量子线路图 - {self.tab_frame}")
        win.geometry("800x600")
        main_frame = ttk.Frame(win)
        main_frame.pack(fill=tk.BOTH, expand=True)
        try:
            fig = circuit_drawer(
                self.circuit,
                output='mpl',
                scale=2.0,
                style={'fontsize': 12}
            )
        except Exception as e:
            messagebox.showerror("绘图失败", f"无法生成线路图:\n{e}")
            return
        canvas = FigureCanvasTkAgg(fig, master=main_frame)
        canvas.draw()
        scrollable_frame = ttk.Frame(main_frame)
        scrollable_frame.pack(fill=tk.BOTH, expand=True)
        h_scroll = ttk.Scrollbar(scrollable_frame, orient=tk.HORIZONTAL)
        v_scroll = ttk.Scrollbar(scrollable_frame, orient=tk.VERTICAL)
        display_canvas = tk.Canvas(
            scrollable_frame,
            xscrollcommand=h_scroll.set,
            yscrollcommand=v_scroll.set,
            bg='white',
            highlightthickness=0
        )
        display_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        h_scroll.config(command=display_canvas.xview)
        v_scroll.config(command=display_canvas.yview)
        canvas_widget = canvas.get_tk_widget()
        def update_scroll_region(event):
            display_canvas.configure(scrollregion=display_canvas.bbox('all'))
        canvas_widget.bind('<Configure>', update_scroll_region)
        from matplotlib.backends.backend_tkagg import NavigationToolbar2Tk
        toolbar_frame = ttk.Frame(main_frame)
        toolbar_frame.pack(side=tk.BOTTOM, fill=tk.X)
        toolbar = NavigationToolbar2Tk(canvas, toolbar_frame)
        toolbar.update()
        win.protocol("WM_DELETE_WINDOW", lambda: (plt.close(fig), win.destroy()))

    def request_redraw(self):
        if self.is_closing:
            return
        if self.redraw_job is not None:
            try:
                self.win.root.after_cancel(self.redraw_job)
            except Exception:
                pass
        self.redraw_job = self.win.root.after(80, self.perform_redraw)

    def perform_redraw(self):
        if self.is_closing:
            return
        self.redraw_job = None
        try:
            self.draw_circuit()
        except Exception:
            pass

    def draw_circuit(self):
        if self.win.circuit is None:
            return
        try:
            fig = circuit_drawer(self.win.circuit, output='mpl', scale=self.circuit_scale)
            img = fig.canvas.copy_from_bbox(fig.bbox)
            img = Image.frombytes('RGB', img.width_height, img.to_string())
            tk_img = ImageTk.PhotoImage(img)
            self.win.circuit_canvas.delete(tk.ALL)
            self.win.circuit_canvas.create_image(0, 0, anchor=tk.NW, image=tk_img)
            self.win.circuit_canvas.image = tk_img
            self.win.circuit_canvas.config(
                scrollregion=self.win.circuit_canvas.bbox(tk.ALL))
            plt.close(fig)
        except Exception:
            pass

    def scale_up(self):
        if self.circuit_scale < 1.2:
            self.circuit_scale += 0.05
            self.win.scale_label.config(text=f"当前倍率: {self.circuit_scale:.2f}x")
            self.request_redraw()

    def scale_down(self):
        if self.circuit_scale > 0.6:
            self.circuit_scale -= 0.05
            self.win.scale_label.config(text=f"当前倍率: {self.circuit_scale:.2f}x")
            self.request_redraw()

    def on_mousewheel(self, event):
        if event.delta > 0:
            self.scale_up()
        else:
            self.scale_down()

    def clear_circuit(self):
        self.circuit = None
        self.current_step = 0
        self.steps = []
        self.formula_images = []
        self.formula_texts = []
        log_msg = "已清空量子线路！\n"
        self.result_text.insert(tk.END, log_msg)
        self.full_log_text += log_msg
        self.circuit_canvas.delete("all")
        self.mini_formula_text.delete(1.0, tk.END)
        self.formula_status.config(text="暂无公式数据")
        self.close_formula()
        self.close_log()
        self.update_qasm()
        self.set_modified(True)

    def reset_simulation(self):
        self.current_step = 0
        self.reset_step(0)
        if not self.use_symbolic:
            self.state_vector = self.state_vector.evalf()
        self.step_label.config(text="当前步骤：0")
        self.state_dim_label.config(text=f"状态向量维度：\
            {self.state_vector.shape[0]}×1")
        log_msg = "已重置推演到初始状态\n"
        self.result_text.insert(tk.END, log_msg)
        self.full_log_text += log_msg
        threading.Thread(target=self.render_formula, daemon=True).start()
        self.set_modified(True)

    def next_step(self):
        if self.is_running_step or self.is_closing:
            return
        self.is_running_step = True
        self.next_btn.config(state="disabled")
        try:
            if self.circuit is None:
                log_msg = "请先点击初始化线路！\n"
                self.result_text.insert(tk.END, log_msg)
                self.full_log_text += log_msg
                return
            if self.current_step >= len(self.steps):
                log_msg = "已完成所有步骤的推演！\n"
                self.result_text.insert(tk.END, log_msg)
                self.full_log_text += log_msg
                return
            step = self.steps[self.current_step]
            gate = step["gate"]
            target = step["target"]
            gate_matrix = step["matrix"]
            state_vector = self.state_vector
            log_msg = f"=== 第{self.current_step+1}步推演 ===\n"
            self.result_text.insert(tk.END, log_msg)
            self.full_log_text += log_msg
            self.state_vector = gate_matrix * state_vector
            if not self.use_symbolic:
                self.state_vector = self.state_vector.evalf()
            current_state_text = self.format_state()
            self.result_text.insert(tk.END,f"应用 {gate} 门到比特 {target}\n")
            self.result_text.insert(tk.END,f"当前量子态: {current_state_text}\n")
            self.result_text.insert(tk.END,\
                f"新状态向量维度: {self.state_vector.shape}\n\n")
            self.step_label.config(text=f"当前步骤：{self.current_step}")
            self.state_dim_label.config(text=\
                f"状态向量维度：{self.state_vector.shape[0]}×1")
            self.result_text.see(tk.END)
            self.current_step += 1
            self.root.after(0, self.render_formula, self.current_step)
        except Exception as e:
            print("推演出错:", e)
        finally:
            self.is_running_step = False
            self.next_btn.config(state="normal")

    def undo_gate(self):
        if not self.validateUndo():
            return
        try:
            last_step = self.steps.pop()
            self.rebuildQuantumCircuit()
            self.updateUndoUI(last_step)
        except Exception as e:
            self.result_text.insert(tk.END, f"❌ 撤销失败: {str(e)}\n")
            self.full_log_text += f"❌ 撤销失败: {str(e)}\n"

    def validateUndo(self):
        if not self.steps:
            messagebox.showinfo("提示", "暂无可撤销的量子门！")
            return False
        if not messagebox.askyesno("确认撤销", "是否确定撤销最后添加的一个量子门？"):
            return False
        return True

    def rebuildQuantumCircuit(self):
        self.circuit = QuantumCircuit(self.num_qubits)
        gate_dispatcher = {
            "H": lambda t, c1, c2: self.circuit.h(t),
            "X": lambda t, c1, c2: self.circuit.x(t),
            "Y": lambda t, c1, c2: self.circuit.y(t),
            "Z": lambda t, c1, c2: self.circuit.z(t),
            "S": lambda t, c1, c2: self.circuit.s(t),
            "T": lambda t, c1, c2: self.circuit.t(t),
            "RX": lambda t, c1, c2: self.circuit.rx(0, t),
            "RY": lambda t, c1, c2: self.circuit.ry(0, t),
            "RZ": lambda t, c1, c2: self.circuit.rz(0, t),
            "CNOT": lambda t, c1, c2: self.circuit.cx(c1, t),
            "CY": lambda t, c1, c2: self.circuit.cy(c1, t),
            "CZ": lambda t, c1, c2: self.circuit.cz(c1, t),
            "SWAP": lambda t, c1, c2: self.circuit.swap(c1, t),
            "CRX": lambda t, c1, c2: self.circuit.crx(0, c1, t),
            "CRY": lambda t, c1, c2: self.circuit.cry(0, c1, t),
            "CRZ": lambda t, c1, c2: self.circuit.crz(0, c1, t),
            "CU1": lambda t, c1, c2: self.circuit.cp(0, c1, t),
            "Toffoli(CCX)": lambda t, c1, c2: self.circuit.ccx(c1, c2, t)
        }
        for step in self.steps:
            gate = step["gate"]
            target = step["target"]
            ctrl1 = step["ctrl1"]
            ctrl2 = step["ctrl2"]
            if gate in gate_dispatcher:
                gate_dispatcher[gate](target, ctrl1, ctrl2)

    def updateUndoUI(self, last_step):
        last_gate = last_step["gate"]
        last_target = last_step["target"]
        
        self.current_step = 0
        self.reset_step(0)
        self.step_label.config(text="当前步骤：0")
        self.state_dim_label.config(text=f"状态向量维度：\
            {self.state_vector.shape[0]}×1")
        
        log_msg = f"已撤销最后添加的 {last_gate} 门（目标比特：{last_target}）\n"
        self.result_text.insert(tk.END, log_msg)
        self.full_log_text += log_msg
        self.formula_status.config(text=f"已初始化，共{len(self.steps)}步演化")
        
        threading.Thread(target=self.request_redraw, daemon=True).start()
        self.formula_images = []
        self.formula_texts = []
        self.mini_formula_text.delete(1.0, tk.END)
        self.update_qasm()
        self.set_modified(True)

    def rebuild_steps(self, angle_strings=None):
        if self.circuit is None:
            return
        self.steps = []
        idx = 0
        for instruction in self.circuit.data:
            gate = instruction.operation
            qargs = instruction.qubits
            gate_name = gate.name.upper()
            angle_sym = self.parseAngleSymbol(idx, angle_strings, gate)
            
            result = self.processGateByType(gate_name, qargs, angle_sym)
            if not result:
                idx += 1
                continue
            
            gate_str, target, ctrl1, ctrl2, angle_sym = result
            self.addGateToSteps(gate_str, target, ctrl1, ctrl2, angle_sym)
            idx += 1