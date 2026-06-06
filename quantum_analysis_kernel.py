import matplotlib.pyplot as plt
import numpy as np
import sympy as sp
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk

class QuantumAnalysisKernel:
    def __init__(self, inner_window):
        self.win = inner_window

    def open_analysis(self):
        if hasattr(self, "analysis_window") and self.analysis_window.winfo_exists():
            self.analysis()
            return
        self.analysis_window = tk.Toplevel(self.root)
        self.analysis_window.title("量子态综合分析")
        self.analysis_window.geometry("800x650")
        notebook = ttk.Notebook(self.analysis_window)
        notebook.pack(fill=tk.BOTH, expand=True)
        self.tab_basis = ttk.Frame(notebook)
        self.tab_prob = ttk.Frame(notebook)
        self.tab_ent = ttk.Frame(notebook)
        self.tab_schmidt = ttk.Frame(notebook)
        self.tab_bloch = ttk.Frame(notebook)
        self.tab_density = ttk.Frame(notebook)
        self.tab_density
        self.tab_bloch
        notebook.add(self.tab_basis, text="基态检测")
        notebook.add(self.tab_prob, text="概率分布")
        notebook.add(self.tab_ent, text="纠缠分析")
        notebook.add(self.tab_schmidt, text="Schmidt分解")
        notebook.add(self.tab_density, text="约化密度矩阵")
        notebook.add(self.tab_bloch, text="Bloch球")
        self.analysis()

    def analysis(self):
        state = self.state_vector
        if state is None:
            for tab in [self.tab_basis, self.tab_density, self.tab_bloch]:
                for w in tab.winfo_children():
                    w.destroy()
                ttk.Label(
                    tab,
                    text="No quantum state available.\nPlease run the circuit first.",
                ).pack(pady=30)
            return
        self.analyzeBasisState()
        self.analyzeMeasurementProb()
        self.analyzeQuantumEntanglement()
        self.setupSchmidtAnalysis()
        self.renderDensityMat()
        self.renderBlochSphere()

    def analyzeBasisState(self):
        state = self.state_vector
        for w in self.tab_basis.winfo_children():
            w.destroy()
        text_basis = tk.Text(self.tab_basis)
        text_basis.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_basis.config(state="normal")
        nonzero = [i for i in range(state.rows) if state[i, 0] != 0]
        if len(nonzero) == 1:
            amp = state[nonzero[0], 0]
            if sp.simplify(amp - 1) == 0:
                text_basis.insert(tk.END, "当前状态是标准计算基态。\n")
            else:
                text_basis.insert(tk.END, "单一基态，但带全局相位。\n")
        else:
            text_basis.insert(tk.END, "当前状态不是单一基态。\n")
        text_basis.config(state="disabled")

    def analyzeMeasurementProb(self):
        state = self.state_vector
        for w in self.tab_prob.winfo_children():
            w.destroy()
        prob_frame = ttk.Frame(self.tab_prob)
        prob_frame.pack(fill=tk.BOTH, expand=True)
        text_prob = tk.Text(self.tab_prob)
        text_prob.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_prob.config(state="normal")
        probabilities = []
        is_numeric = True
        for i in range(state.rows):
            amp = state[i, 0]
            prob = sp.simplify(amp * sp.conjugate(amp))
            probabilities.append(prob)
            basis = format(i, f"0{self.num_qubits}b")
            text_prob.insert(tk.END, f"{basis} : {prob}\n")
            if prob.free_symbols:
                is_numeric = False
        if is_numeric:
            fig = plt.figure(figsize=(6, 4))
            ax = fig.add_subplot(111)
            numeric_probs = [float(sp.N(p)) for p in probabilities]
            labels = [format(i, f"0{self.num_qubits}b") for i in range(state.rows)]
            ax.bar(labels, numeric_probs)
            ax.set_title("Measurement Probability")
            ax.set_ylabel("Probability")
            canvas = FigureCanvasTkAgg(fig, master=prob_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(pady=10)
            plt.close(fig)
        else:
            text_prob.insert(tk.END, "\n符号态无法生成数值柱状图。\n")
        text_prob.config(state="disabled")

    def analyzeQuantumEntanglement(self):
        state = self.state_vector
        for w in self.tab_ent.winfo_children():
            w.destroy()
        text_ent = tk.Text(self.tab_ent)
        text_ent.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_ent.config(state="normal")
        if state.free_symbols:
            if self.num_qubits == 2:
                a, b, c, d = state[0,0], state[1,0], state[2,0], state[3,0]
                M = sp.Matrix([[a,b],[c,d]])
                try:
                    s_vals = M.singular_values()
                    nonzero_s = [s for s in s_vals if sp.simplify(s) != 0]
                    if len(nonzero_s) == 1:
                        text_ent.insert(tk.END, "该态为可分态（符号计算）。\n")
                    else:
                        text_ent.insert(tk.END, "该态为纠缠态（符号计算）。\n")
                except Exception:
                    text_ent.insert(tk.END, "纠缠分析失败。\n")
            else:
                text_ent.insert(tk.END, "符号态无法进行多比特纠缠分析。\n")
        else:
            vec = np.array(state.evalf(), dtype=complex).flatten()
            n = self.num_qubits
            is_entangled = False
            text_ent.insert(tk.END, f"量子比特数：{n}\n")
            text_ent.insert(tk.END, "二分切割纠缠熵：\n")
            for k in range(1, n):
                dimA = 2**k
                dimB = 2**(n-k)
                mat = vec.reshape(dimA, dimB)
                try:
                    U, s, Vh = np.linalg.svd(mat, full_matrices=False)
                    probs = s**2
                    probs = probs[probs > 1e-10]
                    if len(probs) > 1:
                        is_entangled = True
                    entropy = -np.sum(probs * np.log2(probs + 1e-15))
                    text_ent.insert(tk.END, \
                        f"  切割 ({k},{n-k}): 秩={len(probs)}, 熵={entropy:.6f}\n")
                except Exception as e:
                    text_ent.insert(tk.END, f"  切割 ({k},{n-k}) 计算失败: {e}\n")
            if is_entangled:
                text_ent.insert(tk.END, "\n结论：该态为纠缠态。\n")
            else:
                text_ent.insert(tk.END, "\n结论：该态为直积态（可分态）。\n")
        text_ent.config(state="disabled")

    def setupSchmidtAnalysis(self):
        for w in self.tab_schmidt.winfo_children():
            w.destroy()
        control_frame = ttk.Frame(self.tab_schmidt)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        ttk.Label(control_frame, text="选择二分切割:").pack(side=tk.LEFT, padx=5)
        cuts = [f"前 {k} 比特 | 后 {self.num_qubits-k} 比特" for k in range(1, self.num_qubits)]
        if not cuts:
            cuts = ["无切割（单比特）"]
        self.schmidt_cut_var = tk.StringVar()
        cut_combo = ttk.Combobox(control_frame, \
            textvariable=self.schmidt_cut_var,values=cuts, state="readonly", width=20)
        cut_combo.pack(side=tk.LEFT, padx=5)
        if cuts:
            cut_combo.current(0)
        graph_frame = ttk.Frame(self.tab_schmidt)
        graph_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        cut_combo.bind('<<ComboboxSelected>>', lambda e: self.updateSchmidt(graph_frame))
        self.updateSchmidt(graph_frame)

    def updateSchmidt(self, graph_frame):
        for w in graph_frame.winfo_children():
            w.destroy()
        cut_str = self.schmidt_cut_var.get()
        if not cut_str:
            return
        import re
        match = re.search(r'前 (\d+) 比特', cut_str)
        if not match:
            if self.num_qubits == 1:
                k = 1
            else:
                return
        else:
            k = int(match.group(1))
        state = self.state_vector
        n = self.num_qubits
        if state.free_symbols:
            if n == 2:
                a, b, c, d = state[0,0], state[1,0], state[2,0], state[3,0]
                M = sp.Matrix([[a,b],[c,d]])
                try:
                    s_vals = M.singular_values()
                    fig = plt.figure(figsize=(7, 3))
                    ax = fig.add_subplot(111)
                    ax.axis("off")
                    formula_lines = []
                    entropy_expr = 0
                    for i, s in enumerate(s_vals):
                        s2 = sp.simplify(s**2)
                        latex_s = sp.latex(sp.simplify(s))
                        formula_lines.append(rf"$\lambda_{{{i+1}}} = {latex_s}$")
                        if s2 != 0:
                            entropy_expr += -s2 * sp.log(s2, 2)
                    full_formula = "\n".join(formula_lines)
                    ax.text(0.05, 0.85, full_formula, fontsize=14, va="top")
                    entropy_simplified = sp.simplify(entropy_expr)
                    latex_entropy = sp.latex(entropy_simplified)
                    ax.text(0.05, 0.45, rf"$S = {latex_entropy}$", fontsize=14, va="top")
                    if not entropy_simplified.free_symbols:
                        entropy_numeric = float(sp.N(entropy_simplified))
                        ax.text(0.05, 0.25, rf"$S \approx \
                                {entropy_numeric:.6f}$", fontsize=13, va="top")
                    canvas = FigureCanvasTkAgg(fig, master=graph_frame)
                    canvas.draw()
                    canvas.get_tk_widget().pack()
                    plt.close(fig)
                except Exception as e:
                    ttk.Label(graph_frame, text=f"Schmidt分解失败: {e}").pack()
            else:
                ttk.Label(graph_frame, text="符号态仅支持2比特Schmidt分解。").pack()
            return
        try:
            vec = np.array(state.evalf(), dtype=complex).flatten()
            dimA = 2**k
            dimB = 2**(n - k)
            mat = vec.reshape(dimA, dimB)
            U, s, Vh = np.linalg.svd(mat, full_matrices=False)
            tol = 1e-10
            s_filtered = s[s > tol]
            probs = s_filtered**2
            fig = plt.figure(figsize=(7, 3))
            ax = fig.add_subplot(111)
            ax.axis("off")
            y = 0.85
            for i, val in enumerate(s_filtered):
                if i >= 5:
                    ax.text(0.05, y, "...", fontsize=14, va='top')
                    break
                ax.text(0.05, y, rf"$\lambda_{{{i+1}}} = {val:.6f}$", \
                        fontsize=14, va='top')
                y -= 0.15
            entropy = -np.sum(probs * np.log2(probs + 1e-15))
            ax.text(0.05, y, rf"$S = {entropy:.6f}$", fontsize=14, va='top')
            rank = len(s_filtered)
            ax.text(0.05, y - 0.15, rf"Schmidt 秩 = {rank}", fontsize=12, va='top')
            canvas = FigureCanvasTkAgg(fig, master=graph_frame)
            canvas.draw()
            canvas.get_tk_widget().pack()
            plt.close(fig)
        except Exception as e:
            ttk.Label(graph_frame, text=f"Schmidt分解失败: {e}").pack()

    def renderDensityMat(self):
        state = self.state_vector
        for w in self.tab_density.winfo_children():
            w.destroy()
        if state.free_symbols:
            ttk.Label(
                self.tab_density,
                text="Symbolic state cannot render density matrix.",
            ).pack(pady=20)
            return
        try:
            psi = state
            rho = psi * psi.T.conjugate()
            rho_np = np.array(rho.evalf(), dtype=complex)
            num_q = self.num_qubits
            dim = 2 ** num_q
            fig_total = plt.figure(figsize=(4, 4), dpi=120)
            ax_total = fig_total.add_subplot(111)
            im = ax_total.imshow(np.abs(rho_np), cmap="viridis")
            ax_total.set_title("Total Density Matrix |ρ|")
            ax_total.set_xlabel("Column")
            ax_total.set_ylabel("Row")
            fig_total.colorbar(im)
            canvas_total = FigureCanvasTkAgg(fig_total, master=self.tab_density)
            canvas_total.draw()
            canvas_total.get_tk_widget().pack(pady=10)
            plt.close(fig_total)

            ttk.Label(self.tab_density,text="Reduced Density Matrices",\
                      font=("Arial", 11, "bold")).pack(pady=5)
            frame_reduced = ttk.Frame(self.tab_density)
            frame_reduced.pack()
            for q in range(num_q):
                rho_q = self.partialTraceSingle(rho, q, num_q, dim)
                rho_q_np = np.array(rho_q.evalf(), dtype=complex)
                fig = plt.figure(figsize=(2.5, 2.5), dpi=120)
                ax = fig.add_subplot(111)
                im = ax.imshow(np.abs(rho_q_np), cmap="plasma")
                ax.set_title(f"Qubit {q}")
                ax.set_xticks([0,1])
                ax.set_yticks([0,1])
                fig.colorbar(im)
                canvas = FigureCanvasTkAgg(fig, master=frame_reduced)
                canvas.draw()
                canvas.get_tk_widget().pack(side=tk.LEFT, padx=8)
                plt.close(fig)
        except Exception as e:
            ttk.Label(
                self.tab_density,
                text=f"Density render failed: {e}",
                foreground="red"
            ).pack(pady=20)

    def partialTraceSingle(self, rho_full, target, total_qubits, dim):
        rho_red = sp.zeros(2, 2)
        for i in range(dim):
            for j in range(dim):
                bi = format(i, f"0{total_qubits}b")
                bj = format(j, f"0{total_qubits}b")
                keep = True
                for k in range(total_qubits):
                    if k != target and bi[k] != bj[k]:
                        keep = False
                        break
                if keep:
                    row = int(bi[target])
                    col = int(bj[target])
                    rho_red[row, col] += rho_full[i, j]
        return rho_red

    def renderBlochSphere(self):
        state = self.state_vector
        num_q = self.num_qubits
        for w in self.tab_bloch.winfo_children():
            w.destroy()
        if state.free_symbols:
            ttk.Label(
                self.tab_bloch,
                text="Symbolic state cannot render Bloch sphere."
            ).pack(pady=20)
            return
        try:
            outer_canvas = tk.Canvas(self.tab_bloch)
            h_scroll = ttk.Scrollbar(self.tab_bloch,orient="horizontal",\
                                     command=outer_canvas.xview)
            outer_canvas.configure(xscrollcommand=h_scroll.set)
            scroll_frame = ttk.Frame(outer_canvas)
            scroll_frame.bind("<Configure>",lambda e: \
                              outer_canvas.configure(scrollregion=outer_canvas.bbox("all")))
            outer_canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
            outer_canvas.pack(fill=tk.BOTH, expand=True)
            h_scroll.pack(fill=tk.X)
            outer_canvas.bind("<Enter>", lambda e: \
                              outer_canvas.bind_all("<MouseWheel>", self.onBlochMousewheel))
            outer_canvas.bind("<Leave>", lambda e: outer_canvas.unbind_all("<MouseWheel>"))

            psi = state
            rho = psi * psi.T.conjugate()
            dim = 2 ** num_q
            fig = plt.figure(figsize=(4*num_q, 4), dpi=120)
            for q in range(num_q):
                rho_q = self.partialTraceSingle(rho, q, num_q, dim)
                rho_np = np.array(rho_q.evalf(), dtype=complex)
                ax = fig.add_subplot(1, num_q, q+1, projection='3d')
                sigma_x = np.array([[0,1],[1,0]], dtype=complex)
                sigma_y = np.array([[0,-1j],[1j,0]], dtype=complex)
                sigma_z = np.array([[1,0],[0,-1]], dtype=complex)
                rx = float(np.real(np.trace(rho_np @ sigma_x)))
                ry = float(np.real(np.trace(rho_np @ sigma_y)))
                rz = float(np.real(np.trace(rho_np @ sigma_z)))
                norm = np.sqrt(rx*rx + ry*ry + rz*rz)
                purity = float(np.real(np.trace(rho_np @ rho_np)))
                u = np.linspace(0, 2*np.pi, 60)
                v = np.linspace(0, np.pi, 60)
                x = np.outer(np.cos(u), np.sin(v))
                y = np.outer(np.sin(u), np.sin(v))
                z = np.outer(np.ones(np.size(u)), np.cos(v))
                alpha_val = 0.08 + 0.35 * purity
                ax.plot_surface(x, y, z,
                                color=(0.2, 0.4, 1.0, alpha_val),
                                inewidth=0)
                ax.plot([-1,1],[0,0],[0,0], linewidth=2)
                ax.plot([0,0],[-1,1],[0,0], linewidth=2)
                ax.plot([0,0],[0,0],[-1,1], linewidth=2)
                ax.set_xticks([-1, -0.5, 0, 0.5, 1])
                ax.set_yticks([-1, -0.5, 0, 0.5, 1])
                ax.set_zticks([-1, -0.5, 0, 0.5, 1])
                ax.text(0,0,1.15,"|0>", fontsize=10)
                ax.text(0,0,-1.20,"|1>", fontsize=10)
                if norm > 1e-8:
                    ax.plot([0, rx], [0, ry], [0, rz],linewidth=3,color='red')
                    ax.quiver(0, 0, 0,
                              rx, ry, rz,
                              normalize=True,
                              length=1.0,linewidth=3,
                              color='red',arrow_length_ratio=0.25)
                    ax.text(rx, ry, rz,
                            f"({rx:.2f},{ry:.2f},{rz:.2f})",
                            fontsize=8,color='red')
                else:
                    ax.text(0.2,0.2,0.2,"zero", fontsize=10, color='red')
                ax.set_box_aspect([1,1,1])
                ax.set_xlim([-1,1])
                ax.set_ylim([-1,1])
                ax.set_zlim([-1,1])
                ax.set_title(f"Qubit {q}\n|r|={norm:.3f} \
                              purity={purity:.3f}",fontsize=10)
            fig.tight_layout()
            canvas = FigureCanvasTkAgg(fig, master=scroll_frame)
            canvas.draw()
            canvas.get_tk_widget().pack()
            plt.close(fig)
        except Exception as e:
            ttk.Label(self.tab_bloch,text=f"Bloch render failed: \
                      {e}",foreground="red").pack(pady=10)

    def onBlochMousewheel(self, event):
        outer_canvas = event.widget
        outer_canvas.xview_scroll(int(-1 * (event.delta / 120)), "units")

    def detect_entanglement(self):
        if self.num_qubits != 2:
            return None
        vec = self.state_vector
        a = vec[0, 0]
        b = vec[1, 0]
        c = vec[2, 0]
        d = vec[3, 0]
        det = a*d - b*c
        det = sp.simplify(det)
        if det == 0:
            return "Product State"
        else:
            return "Entangled State"
        
    def onBlochMousewheel(self, event):
        outer_canvas = event.widget
        outer_canvas.xview_scroll(int(-1 * (event.delta / 120)), "units")