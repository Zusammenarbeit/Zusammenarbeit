from io import BytesIO
import tkinter as tk
from matplotlib import pyplot as plt
from PIL import ImageTk

class CollectionRenderer:
    def __init__(self, parent):
        self.parent = parent
        self.formula_window = None
        self.detail_formula_canvas = None
        self.detail_formula_text = None
        self.formula_images = []
        self.formula_texts = []

    def canvas_scroll(self, event):
        if event.delta > 0 or event.num == 4:
            self.detail_formula_canvas.yview_scroll(-1, "units")
        elif event.delta < 0 or event.num == 5:
            self.detail_formula_canvas.yview_scroll(1, "units")

    def close_formula(self):
        if self.formula_window:
            self.formula_window.destroy()
            self.formula_window = None

    def refresh_formula(self):
        if not self.formula_window or not tk.Toplevel.winfo_exists(self.formula_window):
            return
        self.detail_formula_canvas.delete("all")
        y_pos = 10
        max_width = 0
        for img in enumerate(self.formula_images):
            self.detail_formula_canvas.create_image(10, y_pos, anchor=tk.NW, image=img)
            img_width = img.width()
            img_height = img.height()

            if img_width > max_width:
                max_width = img_width
            y_pos += img_height + 15
        self.detail_formula_canvas.config(scrollregion=(0, 0, max_width + 20, y_pos + 20))
        self.detail_formula_text.delete(1.0, tk.END)
        self.detail_formula_text.insert(tk.END, "量子态演化完整公式：\n\n")
        for text in self.formula_texts:
            pretty_text = text.replace(r'\sqrt', '√').replace\
                (r'\pi', 'π').replace(r'\frac', '/')
            pretty_text = pretty_text.replace(r'\sin', 'sin').replace(r'\cos', 'cos')
            pretty_text = pretty_text.replace(r'$', '').replace(r'\\', '').replace\
                (r'\rangle', '⟩').replace(r'\langle', '⟨')
            self.detail_formula_text.insert(tk.END, pretty_text + "\n\n")
        self.detail_formula_canvas.yview_moveto(0.0)

    def render_formula(self):
        if self.render_lock.locked():
            return

        def createFormulaFigure(initState):
            fig, ax = plt.subplots(figsize=(12, 1.5), dpi=150)
            ax.axis('off')
            ax.patch.set_facecolor('white')
            formulaContent = f"$|\\psi_0\\rangle = {initState}$"
            ax.text(
                0.05, 0.5,
                formulaContent,
                fontsize=14,
                ha='left',
                va='center',
                math_fontfamily='cm',
                usetex=False
            )
            return fig

        def writeErrorLog(error):
            logMsg = f"渲染初始公式失败: {str(error)}\n"
            def safeOutput():
                if hasattr(self, "result_text") and self.result_text.winfo_exists():
                    self.result_text.insert(tk.END, logMsg)
                    self.result_text.see(tk.END)
            self.root.after(0, safeOutput)
            self.full_log_text += logMsg

        with self.render_lock:
            try:
                initial_state = self.format_state()
                fig = createFormulaFigure(initial_state)
                
                buf = BytesIO()
                fig.savefig(buf, format='png', bbox_inches='tight', dpi=150,\
                             facecolor='white')
                buf.seek(0)
                plt.close(fig)
                
                img = tk.Image.open(buf)
                tk_img = ImageTk.PhotoImage(img)
                self.formula_images = [tk_img]
                self.formula_texts = [f"初始态：$|\\psi_0\\rangle = {initial_state}$"]
                
                pretty_text = initial_state.replace(r'\sqrt', '√').replace\
                    (r'\pi', 'π').replace(r'\frac', '/')
                pretty_text = pretty_text.replace(r'\sin', 'sin').replace(r'\cos', 'cos')
                self.root.after(0, lambda: self.update_miniformula\
                                (f"初始态：|ψ₀⟩ = {pretty_text}"))
                self.root.after(0, self.refresh_formula)

            except Exception as e:
                writeErrorLog(e)