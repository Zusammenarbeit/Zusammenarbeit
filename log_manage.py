from tkinter import ttk
import tkinter as tk
from tkinter import messagebox, scrolledtext, Toplevel

class LogManager:
    def __init__(self):
        self.full_log_text = ""
        self.log_window = None

    def close_log(self):
        if self.log_window:
            self.log_window.destroy()
            self.log_window = None

    def clear_full_log(self):
        if messagebox.askyesno("确认清空", "是否确定清空所有推演日志？"):
            self.full_log_text = ""
            self.full_log_text_widget.delete(1.0, tk.END)
            self.full_log_text_widget.insert(0.0, "日志已清空！")

    def open_log(self):
        if self.log_window and tk.Toplevel.winfo_exists(self.log_window):
            self.log_window.lift()
            self.log_window.focus()
            return
        self.log_window = Toplevel(self.root)
        self.log_window.title("完整推演日志详情")
        self.log_window.geometry(f"{int(self.screen_width*0.7)}x{int(self.screen_height*0.6)}")
        self.log_window.transient(self.root)
        self.log_window.protocol("WM_DELETE_WINDOW", self.close_log)
        main_frame = ttk.Frame(self.log_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        ttk.Label(main_frame, text="量子线路推演完整日志", 
            font=("SimHei", 14, "bold")).pack(pady=5)
        log_text_frame = ttk.LabelFrame(main_frame, text="完整推演记录（可复制）")
        log_text_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        self.full_log_text_widget = scrolledtext.ScrolledText(
            log_text_frame, wrap=tk.WORD, font=("Consolas", 11), height=20)
        self.full_log_text_widget.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        if self.full_log_text:
            self.full_log_text_widget.insert(tk.END, self.full_log_text)
        else:
            self.full_log_text_widget.insert(0.0, "暂无推演日志，请先初始化线路并添加量子门。")
        ttk.Button(main_frame, text="清空完整日志", command=self.clear_full_log,
                   style="Red.TButton").pack(side=tk.RIGHT, pady=5)