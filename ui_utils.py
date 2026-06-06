import tkinter as tk
from tkinter import messagebox, simpledialog, ttk


class UIUtils:
    @staticmethod
    def show_warning(msg):
        messagebox.showwarning("警告", msg)

    @staticmethod
    def show_confirm(msg, title="确认"):
        return messagebox.askyesno(title, msg)

    @staticmethod
    def show_info(msg, title="提示"):
        messagebox.showinfo(title, msg)

    @staticmethod
    def ask_string(title, prompt, initial_value=""):
        return simpledialog.askstring(title, prompt, initialvalue=initial_value)

    @staticmethod
    def create_tooltip(widget, text, root):
        tooltip = None

        def show_tooltip(event):
            nonlocal tooltip
            if tooltip:
                tooltip.destroy()
            x = widget.winfo_rootx() + widget.winfo_width() + 5
            y = widget.winfo_rooty()
            tooltip = tk.Toplevel(root)
            tooltip.wm_overrideredirect(True)
            tooltip.wm_geometry(f"+{x}+{y}")
            label = ttk.Label(tooltip, text=text, background="#ffffe0",\
                               relief=tk.SOLID, borderwidth=1)
            label.pack(padx=2, pady=2)

        def hide_tooltip(event):
            nonlocal tooltip
            if tooltip:
                tooltip.destroy()
                tooltip = None

        widget.bind("<Enter>", show_tooltip)
        widget.bind("<Leave>", hide_tooltip)
        return show_tooltip, hide_tooltip