import tkinter as tk
from tkinter import ttk
from ui_utils import UIUtils


class MenuToolbarBuilder:
    def __init__(self, root, main_app):
        self.root = root
        self.main_app = main_app
        self.style = ttk.Style()

    def build_menubar(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        self._build_file_menu(menubar)
        self._build_edit_menu(menubar)
        self._build_view_menu(menubar)
        self._build_help_menu(menubar)
        return menubar

    def _build_file_menu(self, menubar):
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="新建标签页", 
            command=self.main_app.new_tab, accelerator="Ctrl+N")
        file_menu.add_command(label="关闭当前标签页", command=self.main_app.close_current_tab)
        file_menu.add_separator()
        file_menu.add_command(label="保存", 
            command=self.main_app.save_tab, accelerator="Ctrl+S")
        file_menu.add_command(label="另存为", command=self.main_app.save_as_current_tab)
        file_menu.add_command(label="全部保存", 
            command=self.main_app.save_all_tabs, accelerator="Ctrl+Shift+S")
        file_menu.add_separator()
        file_menu.add_command(label="导入线路文件(I)", 
            command=self.main_app.import_qasm, accelerator="Ctrl+I")
        file_menu.add_command(label="导出线路文件(E)", 
            command=self.main_app.export_qasm, accelerator="Ctrl+E")
        file_menu.add_separator()
        file_menu.add_command(label="导出PDF报告(P)", 
            command=self.main_app.export_pdf, accelerator="Ctrl+P")
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)

    def _build_edit_menu(self, menubar):
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="编辑(E)", menu=edit_menu)
        edit_menu.add_command(label="添加量子门(A)", 
            command=self.main_app.add_gate_tab, accelerator="Ctrl+A")
        edit_menu.add_command(label="撤销上一步(U)", 
            command=self.main_app.undo_tab, accelerator="Ctrl+Z")
        edit_menu.add_separator()
        edit_menu.add_command(label="清空线路(C)", 
            command=self.main_app.clear_circuit_tab, accelerator="Ctrl+Shift+C")
        edit_menu.add_separator()
        edit_menu.add_command(label="下一步推演(N)", 
            command=self.main_app.next_step_current_tab, accelerator="Ctrl+→")
        edit_menu.add_command(label="重置推演(R)", 
            command=self.main_app.reset_simulation, accelerator="Ctrl+R")

    def _build_view_menu(self, menubar):
        view_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="视图(V)", menu=view_menu)
        view_menu.add_command(label="公式窗口(F)",
            command=self.main_app.open_formula, accelerator="Ctrl+F")
        view_menu.add_command(label="日志窗口(L)", 
            command=self.main_app.open_log, accelerator="Ctrl+L")
        view_menu.add_command(label="量子态分析窗口(A)", 
            command=self.main_app.open_analysis, accelerator="Ctrl+Shift+A")
        view_menu.add_separator()
        view_menu.add_command(label="查看当前线路脚本(Q)", 
            command=self.main_app.open_qasm, accelerator="Ctrl+Q")
        view_menu.add_separator()
        view_menu.add_command(label="放大线路图(+)", 
            command=self.main_app.scale_up, accelerator="Ctrl++")
        view_menu.add_command(label="缩小线路图(-)", 
            command=self.main_app.scale_down, accelerator="Ctrl+-")

    def _build_help_menu(self, menubar):
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助(H)", menu=help_menu)
        help_menu.add_command(label="开发者说明(D)", command=self.main_app.open_dev_note)
        help_menu.add_command(label="关于(About)", command=self.main_app.show_about)

    def build_toolbar(self):
        self.style.theme_use('clam')
        self.style.configure('TNotebook.Tab', padding=[12, 4], background='lightgray')
        self.style.map('TNotebook.Tab', background=[('!selected', 'white')])
        self.style.configure('Toolbar.TButton', padding=(5, 1))

        toolbar = ttk.Frame(self.root)
        toolbar.pack(side=tk.TOP, fill=tk.X)
        buttons = [
            ("🔄", self.main_app.init_circuit_current_tab, "初始化线路 (Ctrl+N)"),
            ("➕", self.main_app.add_gate_tab, "添加量子门 (Ctrl+A)"),
            ("↩️", self.main_app.undo_tab, "撤销上一步 (Ctrl+Z)"),
            ("▶", self.main_app.next_step_current_tab, "下一步推演 (Ctrl+→)"),
            ("🔄", self.main_app.reset_simulation, "重置推演 (Ctrl+R)"),
            ("📄", self.main_app.open_formula, "打开公式窗口 (Ctrl+F)"),
            ("📊", self.main_app.open_analysis, "打开量子态分析窗口 (Ctrl+Shift+A)"),
        ]

        for text, cmd, tooltip_text in buttons:
            btn = ttk.Button(toolbar, text=text, 
                command=cmd, width=3, style='Toolbar.TButton')
            btn.pack(side=tk.LEFT, padx=2)
            UIUtils.create_tooltip(btn, tooltip_text, self.root)

        return toolbar