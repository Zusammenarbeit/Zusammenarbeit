# 抽离标签页核心管理逻辑，消除原代码中重复的标签页操作
import tkinter as tk
from tkinter import ttk
from InnerWindow import InnerWindow
from ui_utils import UIUtils


class TabManager:
    def __init__(self, notebook, root, main_app):
        self.notebook = notebook
        self.root = root
        self.main_app = main_app
        self.tabs = []
        self.tab_counter = 0
        self.plus_tab_frame = None

    def new_tab(self):
        self.tab_counter += 1
        tab_frame = ttk.Frame(self.notebook)
        circuit_tab = InnerWindow(
            tab_frame,
            num_qubits=2,
            on_modified=lambda modified: self.update_tab_title(tab_frame, modified),
            main_app=self.main_app
        )
        circuit_tab.pack(fill=tk.BOTH, expand=True)
        tab_frame.circuit_tab = circuit_tab
        try:
            if self.plus_tab_frame is not None:
                plus_index = self.notebook.index(self.plus_tab_frame)
                self.notebook.insert(plus_index, tab_frame, text=f"线路 {self.tab_counter}")
            else:
                self.notebook.add(tab_frame, text=f"线路 {self.tab_counter}")
        except tk.TclError:
            self.notebook.add(tab_frame, text=f"线路 {self.tab_counter}")

        self.tabs.append(circuit_tab)
        self.notebook.select(tab_frame)
        return circuit_tab

    def close_tab_by_frame(self, tab_frame):
        if tab_frame == self.plus_tab_frame:
            return
        
        tab = getattr(tab_frame, "circuit_tab", None)
        if tab and tab.modified and not UIUtils.show_confirm("关闭", "当前标签页未保存，确定关闭？"):
            return
        
        if tab and tab in self.tabs:
            self.tabs.remove(tab)
        self.notebook.forget(tab_frame)
        if not self.has_normal_tabs():
            self.new_tab()

    def rename_tab(self, tab_frame):
        idx = self.notebook.index(tab_frame)
        old_name = self.notebook.tab(idx, "text")
        new_name = UIUtils.ask_string("重命名", "输入新标签名:", old_name)
        if new_name:
            self.notebook.tab(idx, text=new_name)

    def update_tab_title(self, tab_frame, modified):
        idx = self.notebook.index(tab_frame)
        current_title = self.notebook.tab(idx, "text")
        if modified and not current_title.endswith("*"):
            self.notebook.tab(idx, text=current_title + "*")
        elif not modified and current_title.endswith("*"):
            self.notebook.tab(idx, text=current_title[:-1])

    def has_normal_tabs(self):
        for tab_id in self.notebook.tabs():
            tab_frame = self.notebook.nametowidget(tab_id)
            if tab_frame != self.plus_tab_frame:
                return True
        return False

    def plus_tab(self):
        self.plus_tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.plus_tab_frame, text="+")

    def plus_convert_tab(self, plus_frame):
        for child in plus_frame.winfo_children():
            child.destroy()
        self.tab_counter += 1
        new_title = f"线路 {self.tab_counter}"
        new_circuit_tab = InnerWindow(
            plus_frame,
            num_qubits=2,
            on_modified=lambda modified: self.update_tab_title(plus_frame, modified),
            main_app=self.main_app
        )
        new_circuit_tab.pack(fill=tk.BOTH, expand=True)
        plus_frame.circuit_tab = new_circuit_tab
        self.notebook.tab(plus_frame, text=new_title)
        self.tabs.append(new_circuit_tab)
        self.plus_tab()
        self.notebook.select(plus_frame)

    def get_tab_index_by_event(self, event):
        try:
            return self.notebook.index(f"@{event.x},{event.y}")
        except tk.TclError:
            return None

    def get_tab_frame_by_index(self, index):
        if index is None:
            return None
        return self.notebook.nametowidget(self.notebook.tabs()[index])