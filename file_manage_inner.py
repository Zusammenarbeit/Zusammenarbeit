from tkinter import messagebox
from tkinter import filedialog

class FileManager:
    def __init__(self, main_app=None):
        self.filepath = None
        self.modified = False
        self.main_app = main_app

    def save(self):
        if not self.filepath:
            return self.save_as()
        try:
            qasm_str = self.generate_qasm()
            with open(self.filepath, 'w', encoding='utf-8') as f:
                f.write(qasm_str)

            self.modified = False
            if self.main_app:
                self.main_app.update_tab_title(self.tab_frame, False)
            return True

        except Exception as e:
            messagebox.showerror("保存失败", str(e))
            return False

    def save_as(self):
        default_name, initial_dir = self.get_default_save_info()
        filename = filedialog.asksaveasfilename(
            title="另存为",
            defaultextension=".qasm",
            initialfile=default_name,
            initialdir=initial_dir,
            filetypes=[("QASM files", "*.qasm"), ("All files", "*.*")]
        )
        if not filename:
            return False
        self.filepath = filename
        self.save()
        return True