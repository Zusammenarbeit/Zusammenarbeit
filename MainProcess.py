import matplotlib.pyplot as plt
import tkinter as tk
import warnings
from ExternalWindow import ExternalWindow

warnings.filterwarnings("ignore", category=DeprecationWarning, module="qiskit")
warnings.filterwarnings("ignore")  

plt.rcParams["font.family"] = ["SimHei", "SimSun"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["text.usetex"] = False
plt.rcParams["mathtext.fontset"] = "cm"
plt.rcParams["mathtext.rm"] = "cm"
plt.rcParams["mathtext.it"] = "cm:italic"
plt.rcParams["mathtext.bf"] = "cm:bold"
plt.rcParams["figure.dpi"] = 150
plt.rcParams["savefig.dpi"] = 150
plt.rcParams["savefig.facecolor"] = "white"
plt.rcParams["savefig.bbox"] = "tight"
plt.rcParams["image.interpolation"] = "none"
plt.rcParams["mathtext.rm"] = "serif"

if __name__ == "__main__":
    root = tk.Tk()
    app = ExternalWindow(root)
    root.mainloop()