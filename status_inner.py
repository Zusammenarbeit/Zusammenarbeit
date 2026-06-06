import tkinter as tk

class StatusInner:
    def __init__(self, root, on_modified=None): 
        self.root = root
        self.on_modified = on_modified
        self.modified = False
        self.is_closing = False
        self.formula_job = None

    def on_closing(self):
        self.is_closing = True
        if self.formula_job is not None:
            try:
                self.root.after_cancel(self.formula_job)
            except:
                pass
        self.root.destroy()

    def set_modified(self, modified=True):
        self.modified = modified
        if self.on_modified:
            self.on_modified(modified)

    def qubit_num_update(self):
        try:
            new_num = int(self.qubit_spinbox.get())
            if new_num < 1:
                new_num = 1
            elif new_num > self.max_qubits:
                new_num = self.max_qubits
            self.num_qubits = new_num
            self.target_spinbox.config(to=self.num_qubits-1)
            self.ctrl1_spinbox.config(to=self.num_qubits-1)
            self.ctrl2_spinbox.config(to=self.num_qubits-1)
            for spinbox in [self.target_spinbox, self.ctrl1_spinbox, self.ctrl2_spinbox]:
                val = int(spinbox.get()) if spinbox.get().strip() else 0
                if val >= self.num_qubits:
                    spinbox.delete(0, tk.END)
                    spinbox.insert(0, "0")
            for i in range(self.max_qubits):
                frame, rb0, rb1 = self.init_state_controls[i]
                if i < self.num_qubits:
                    frame.grid()
                else:
                    frame.grid_remove()
            self.qubit_tip.config(text=f"当前比特索引：0-{self.num_qubits-1}")
            log_msg = f"已切换到{self.num_qubits}个量子比特\n"
            self.result_text.insert(tk.END, log_msg)
            self.full_log_text += log_msg

        except ValueError:
            log_msg = "量子比特数必须是1-8之间的整数！\n"
            self.result_text.insert(tk.END, log_msg)
            self.full_log_text += log_msg
            self.num_qubits = 2
            self.qubit_spinbox.delete(0, tk.END)
            self.qubit_spinbox.insert(0, "2")
            self.qubit_tip.config(text=f"当前比特索引：0-{self.num_qubits-1}")