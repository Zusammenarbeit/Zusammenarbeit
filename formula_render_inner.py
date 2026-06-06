import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class FormulaRenderer:
    def __init__(self, inner_window):
        self.win = inner_window
        self.formula_window = None
        self.formula_canvas = None
        self.formula_fig = None
        self.formula_job = None

    def render_formula(self):
        if self.win.is_closing:
            return
        if self.formula_job is not None:
            try:
                self.win.root.after_cancel(self.formula_job)
            except Exception:
                pass
        self.formula_job = self.win.root.after(50, self._render_formula_task)

    def _render_formula_task(self):
        if self.win.is_closing or not self.win.steps:
            self.win.mini_formula_text.delete(1.0, tk.END)
            return
        try:
            current_step_idx = self.win.current_step - 1
            if 0 <= current_step_idx < len(self.win.formula_texts):
                formula_text = self.win.formula_texts[current_step_idx]
                self.win.mini_formula_text.delete(1.0, tk.END)
                self.win.mini_formula_text.insert(tk.END, formula_text)
        except Exception:
            pass

    def open_formula(self):
        if self.formula_window is not None:
            try:
                self.formula_window.lift()
                return
            except Exception:
                pass
        self.formula_window = tk.Toplevel(self.win.root)
        self.formula_window.title("完整演化公式")
        self.formula_window.geometry("900x600")
        main_frame = ttk.Frame(self.formula_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        self._draw_formula_window(main_frame)
        self.formula_window.protocol("WM_DELETE_WINDOW", self._close_formula_window)

    def _draw_formula_window(self, frame):
        if self.win.current_step == 0 or not self.win.steps:
            ttk.Label(frame, text="暂无演化公式").pack(expand=True)
            return
        try:
            self.formula_fig = plt.Figure(figsize=(10, 6), dpi=100)
            ax = self.formula_fig.add_subplot(111)
            ax.axis('off')
            current_idx = self.win.current_step - 1
            if 0 <= current_idx < len(self.win.formula_texts):
                latex_str = self.win.formula_texts[current_idx]
                ax.text(0.5, 0.5, f"${latex_str}$", 
                    fontsize=12, ha='center', va='center', wrap=True)
            self.formula_canvas = FigureCanvasTkAgg(self.formula_fig, frame)
            self.formula_canvas.draw()
            self.formula_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        except Exception:
            ttk.Label(frame, text="公式渲染失败").pack(expand=True)

    def _close_formula_window(self):
        if self.formula_fig:
            plt.close(self.formula_fig)
        if self.formula_window:
            self.formula_window.destroy()
        self.formula_window = None
        self.formula_canvas = None
        self.formula_fig = None

    def window_resize(self, event):
        if self.circuit is not None and event.widget == self.root:
            self._safe_after(100, self.draw_circuit)

    def update_miniformula(self, text):
        self.mini_formula_text.delete(1.0, tk.END)
        self.mini_formula_text.insert(tk.END, text)