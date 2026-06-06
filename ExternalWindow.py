# 整合所有拆分模块，保留核心调度逻辑，消除重复代码
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox
from ui_utils import UIUtils
from tab_management import TabManager
from menu_toolbar import MenuToolbarBuilder


class ExternalWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("量子线路推演模拟平台")

        self.menu_builder = MenuToolbarBuilder(root, self)
        self.menu_builder.build_menubar()
        self.menu_builder.build_toolbar()

        notebook_container = ttk.Frame(root)
        notebook_container.pack(fill=tk.BOTH, expand=True)
        self.notebook = ttk.Notebook(notebook_container)
        self.notebook.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.tab_manager = TabManager(self.notebook, root, self)
        self.current_tab = None

        self._bind_events()

        self.tab_manager.new_tab()
        self.tab_manager.plus_tab()

    def _bind_events(self):
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        self.notebook.bind("<Button-3>", self.right_click)
        self.notebook.bind("<Button-2>", self.middle_click)
        self.notebook.bind("<Button-1>", self.on_tab_click)
        shortcuts = {
            "<Control-n>": self.new_tab,
            "<Control-s>": self.save_tab,
            "<Control-Shift-S>": self.save_all_tabs,
            "<Control-i>": self.import_qasm,
            "<Control-e>": self.export_qasm,
            "<Control-p>": self.export_pdf,
            "<Control-a>": self.add_gate_tab,
            "<Control-z>": self.undo_tab,
            "<Control-Shift-C>": self.clear_circuit_tab,
            "<Control-Right>": self.next_step_current_tab,
            "<Control-r>": self.reset_simulation,
            "<Control-f>": self.open_formula,
            "<Control-l>": self.open_log,
            "<Control-Shift-A>": self.open_analysis,
            "<Control-q>": self.open_qasm,
            "<Control-Shift-equal>": self.scale_up,
            "<Control-KP_Add>": self.scale_up,
            "<Control-minus>": self.scale_down,
            "<Control-KP_Subtract>": self.scale_down,
        }

        for key, func in shortcuts.items():
            self.root.bind_all(key, lambda e, f=func: (f(), "break")[1])

    def on_tab_click(self, event):
        index = self.tab_manager.get_tab_index_by_event(event)
        tab_frame = self.tab_manager.get_tab_frame_by_index(index)
        if tab_frame == self.tab_manager.plus_tab_frame:
            self.notebook.forget(self.tab_manager.plus_tab_frame)
            self.tab_manager.new_tab()
            self.tab_manager.plus_tab()
            return "break"

    def on_tab_changed(self, event):
        current = self.notebook.select()
        if not current:
            self.current_tab = None
            return

        tab_frame = self.notebook.nametowidget(current)
        if tab_frame == self.tab_manager.plus_tab_frame:
            self.root.after(0, 
                lambda pf=tab_frame: self.tab_manager.plus_convert_tab(pf))
            return

        self.current_tab = getattr(tab_frame, "circuit_tab", None)

    def right_click(self, event):
        index = self.tab_manager.get_tab_index_by_event(event)
        tab_frame = self.tab_manager.get_tab_frame_by_index(index)
        if tab_frame == self.tab_manager.plus_tab_frame:
            return

        tab = getattr(tab_frame, "circuit_tab", None)
        if not tab:
            return

        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="关闭", 
            command=lambda: self.tab_manager.close_tab_by_frame(tab_frame))
        menu.add_command(label="重命名", 
            command=lambda: self.tab_manager.rename_tab(tab_frame))
        menu.add_separator()
        menu.add_command(label="新建标签页", command=self.new_tab)
        menu.post(event.x_root, event.y_root)

    def middle_click(self, event):
        index = self.tab_manager.get_tab_index_by_event(event)
        tab_frame = self.tab_manager.get_tab_frame_by_index(index)
        self.tab_manager.close_tab_by_frame(tab_frame)

    def new_tab(self):
        return self.tab_manager.new_tab()

    def close_current_tab(self):
        current = self.notebook.select()
        if not current:
            return
        tab_frame = self.notebook.nametowidget(current)
        self.tab_manager.close_tab_by_frame(tab_frame)

    def import_qasm(self):
        if not self.current_tab:
            UIUtils.show_warning("没有激活的标签页")
            return
        
        filename = filedialog.askopenfilename(
            title="选择QASM文件",
            filetypes=[("QASM files", "*.qasm"), ("All files", "*.*")]
        )
        if not filename:
            return

        answer = messagebox.askyesnocancel(
            "导入",
            "是否覆盖当前标签页？\n选择“是”覆盖当前页，选择“否”新建标签页导入。",
            default=messagebox.YES
        )
        if answer is None:
            return

        if answer:
            self.current_tab._import_qasm(filepath=filename)
        else:
            new_tab = self.new_tab()
            new_tab.import_qasm(filepath=filename)

    def export_qasm(self):
        if not self.current_tab:
            UIUtils.show_warning("没有激活的标签页")
            return
        self.current_tab._export_qasm()

    def export_pdf(self):
        if self.current_tab:
            self.current_tab._export_pdf_report()

    def open_dev_note(self):
        win = tk.Toplevel(self.root)
        win.title("开发者说明")
        win.geometry("700x500")
        text = scrolledtext.ScrolledText(win, wrap=tk.WORD, font=("Consolas", 11))
        text.pack(fill=tk.BOTH, expand=True)
        placeholder = """
        ==============================
        量子线路推演模拟平台
        开发者说明
        ==============================

        1. 项目背景
        目前市面上虽然有一些量子电路模拟器，但大多只支持数值计算，对于理论推算我们还需要软件能够支持符号计算。本项目旨在打造一个功能丰富、界面友好、适合教学和研究的量子线路推演模拟平台。

        2，主要功能
        - 量子线路构建：最高支持8个量子比特，支持单比特门、双比特门、三比特门等多种门类型，用户可以自由添加、删除和修改量子门。
        - 支持符号计算：用户可以使用符号参数（如θ、φ）定义旋转门，并在推演过程中得到符号化的状态向量和公式。
        - 多标签页管理：用户可以同时打开多个量子线路，每个线路在独立的标签页中进行编辑和推演。
        - 推演计算：用户可以逐步推演量子线路，观察每一步的状态变化，并支持重置和撤销操作。
        - 独立窗口展示：用户可以在独立窗口中查看每一步的公式、推演日志和量子态分析结果。
        - 文件操作：支持将量子线路导出为QASM文件，或从QASM文件导入线路，方便与其他量子计算软件进行交互，也支持符号导出（注释的形式）。
        - PDF报告生成：用户可以将当前线路的推演过程和结果导出为PDF格式的实验报告，方便分享和归档。
        - 量子态分析：提供量子态的可视化分析工具，如布洛赫球、振幅分布图、纠缠态等，帮助用户更直观地理解量子态的变化。
         
        3.操作注意
        - 由于支持符号计算，某些复杂线路的推演可能会比较慢，建议在添加大量门或使用复杂符号时耐心等待，若量子比特数较多，建议先使用数值参数进行测试。
        - 在使用文件导入功能时，请确保QASM文件的语法正确，并且与当前Qiskit版本兼容（2.0或3.0），否则可能会导入失败。
        - 勿重复点击一些按钮（如添加门、下一步推演等），以免造成不必要的计算负担或界面卡顿。
        - 量子态分析工具目前仅支持纯态的分析，对于混态或某些特殊状态可能无法正确显示，请根据实际情况使用。此外，窗口需要最大化展示，以避免部分内容被遮挡。
        - 目前版本的功能较为基础，需要灵活运用。后续版本将根据用户反馈进行优化和功能扩展，欢迎提出宝贵意见和建议。
        """
        text.insert(tk.END, placeholder)
        text.config(state="disabled")

    def show_about(self):
        pass#涉及到本人名字，用pass替代

    def init_circuit_current_tab(self):
        if self.current_tab:
            self.current_tab._init_circuit()

    def open_formula(self):
        if self.current_tab:
            self.current_tab._open_formula_window()

    def open_log(self):
        if self.current_tab:
            self.current_tab._open_log_window()

    def open_qasm(self):
        if self.current_tab:
            self.current_tab._open_qasm_window()

    def open_analysis(self):
        if self.current_tab:
            self.current_tab._open_analysis_window()

    def scale_up(self):
        if self.current_tab:
            self.current_tab._scale_up()

    def scale_down(self):
        if self.current_tab:
            self.current_tab._scale_down()

    def add_gate_tab(self):
        if self.current_tab:
            self.current_tab._add_gate()

    def undo_tab(self):
        if self.current_tab:
            self.current_tab._undo_last_gate()

    def clear_circuit_tab(self):
        if self.current_tab:
            self.current_tab._clear_circuit()

    def next_step_current_tab(self):
        if self.current_tab:
            self.current_tab._next_step()

    def reset_simulation(self):
        if self.current_tab:
            self.current_tab._reset_simulation()

    def save_tab(self):
        if self.current_tab:
            self.current_tab.save()

    def save_as_current_tab(self):
        if self.current_tab:
            self.current_tab.save_as()

    def save_all_tabs(self):
        for tab in self.tab_manager.tabs:
            if not tab.filepath:
                result = tab.save_as()
                if not result:
                    return
            else:
                tab.save()