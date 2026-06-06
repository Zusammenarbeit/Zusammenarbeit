import tkinter as tk
from tkinter import ttk, scrolledtext

def setup_style(inner_window):
    style = ttk.Style()
    style.configure("White.TFrame", background='white')

def setup_screen_size(inner_window):
    inner_window.screen_width = inner_window.root.winfo_screenwidth()
    inner_window.screen_height = inner_window.root.winfo_screenheight()

def create_main_layout(inner_window):
    main_window = ttk.PanedWindow(inner_window, orient=tk.HORIZONTAL)
    main_window.pack(fill=tk.BOTH, expand=True, padx=0, pady=2)
    
    left_part = ttk.Frame(main_window, width=200, style="White.TFrame")
    main_window.add(left_part, weight=0)
    left_part.pack_propagate(False)
    
    middle_part = ttk.Frame(main_window, style="White.TFrame")
    main_window.add(middle_part, weight=8)
    
    right_part = ttk.Frame(main_window, width=300, style="White.TFrame")
    main_window.add(right_part, weight=0)
    right_part.pack_propagate(False)
    
    inner_window.main_window = main_window
    inner_window.left_part = left_part
    inner_window.middle_part = middle_part
    inner_window.right_part = right_part

def create_qubit_config(inner_window):
    qubit_frame = ttk.LabelFrame(inner_window.left_part, text="量子比特配置")
    qubit_frame.pack(fill=tk.X, padx=5, pady=5)
    
    ttk.Label(qubit_frame, text="比特数量(1-8):").grid(row=0, column=0, 
                                                   padx=5, pady=5, sticky=tk.W)
    
    inner_window.qubit_spinbox = ttk.Spinbox(qubit_frame, 
                                             from_=1, to=8, width=8, 
                                             command=inner_window.qubit_num_update)
    inner_window.qubit_spinbox.delete(0, tk.END)
    inner_window.qubit_spinbox.insert(0, str(inner_window.num_qubits))
    inner_window.qubit_spinbox.grid(row=0, column=1, padx=5, pady=5)
    
    inner_window.qubit_tip = ttk.Label(qubit_frame, 
        text=f"当前索引：0-{inner_window.num_qubits-1}", foreground="blue")
    inner_window.qubit_tip.grid(row=1, column=0, 
                                columnspan=2, padx=5, pady=2, sticky=tk.W)

def create_init_state(inner_window):
    init_state_frame = ttk.LabelFrame(inner_window.left_part, text="初始量子态")
    init_state_frame.pack(fill=tk.X, padx=5, pady=5)
    
    inner_window.init_state_vars = []
    inner_window.init_state_controls = []
    for i in range(8):
        var = tk.IntVar(value=0)
        inner_window.init_state_vars.append(var)
        frame = ttk.Frame(init_state_frame)
        frame.grid(row=i, column=0, columnspan=2, padx=5, pady=2, sticky=tk.W)
        ttk.Label(frame, text=f"比特{i}:").pack(side=tk.LEFT)
        rb0 = ttk.Radiobutton(frame, text="|0⟩", variable=var, value=0)
        rb1 = ttk.Radiobutton(frame, text="|1⟩", variable=var, value=1)
        rb0.pack(side=tk.LEFT, padx=5)
        rb1.pack(side=tk.LEFT)
        inner_window.init_state_controls.append((frame, rb0, rb1))

def create_bit_select(inner_window):
    bit_select_frame = ttk.LabelFrame(inner_window.left_part, text="目标/控制比特")
    bit_select_frame.pack(fill=tk.X, padx=5, pady=5)
    
    ttk.Label(bit_select_frame, text="目标比特:").grid(row=0, column=0, 
        padx=5, pady=2, sticky=tk.W)
    inner_window.target_spinbox = ttk.Spinbox(bit_select_frame, 
        from_=0, to=inner_window.num_qubits-1, width=6)
    inner_window.target_spinbox.insert(0, "0")
    inner_window.target_spinbox.grid(row=0, column=1, padx=5, pady=2)

    ttk.Label(bit_select_frame, text="控制比特1:").grid(row=1, column=0, 
        padx=5, pady=2, sticky=tk.W)
    inner_window.ctrl1_spinbox = ttk.Spinbox(bit_select_frame, 
        from_=0, to=inner_window.num_qubits-1, width=6)
    inner_window.ctrl1_spinbox.insert(0, "1")
    inner_window.ctrl1_spinbox.grid(row=1, column=1, padx=5, pady=2)

    inner_window.ctrl2_frame = ttk.Frame(bit_select_frame)
    ttk.Label(inner_window.ctrl2_frame, text="控制比特2:").grid(row=0, column=0, 
        padx=5, pady=2, sticky=tk.W)
    inner_window.ctrl2_spinbox = ttk.Spinbox(inner_window.ctrl2_frame, 
        from_=0, to=inner_window.num_qubits-1, width=6)
    inner_window.ctrl2_spinbox.insert(0, "2")
    inner_window.ctrl2_spinbox.grid(row=0, column=1, padx=5, pady=2)
    inner_window.ctrl2_frame.grid(row=2, column=0, columnspan=2, padx=5, pady=2)
    inner_window.ctrl2_frame.grid_remove()

def create_add_gate_button(inner_window):
    add_btn_frame = ttk.Frame(inner_window.left_part)
    add_btn_frame.pack(fill=tk.X, padx=5, pady=2)
    ttk.Button(add_btn_frame, text="添加量子门", 
        command=inner_window.gate_addition).pack(fill=tk.X)

def create_gate_library(inner_window):
    gate_frame = ttk.LabelFrame(inner_window.left_part, text="量子门库")
    gate_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    ttk.Label(gate_frame, text="门类型:").pack(anchor=tk.W, padx=5, pady=2)
    
    inner_window.gate_category_var = tk.StringVar(value="单比特门")
    inner_window.gate_category_combo = ttk.Combobox(gate_frame, 
        textvariable=inner_window.gate_category_var, 
        values=["单比特门", "双比特门", "三比特门"], width=15, state="readonly")
    inner_window.gate_category_combo.pack(fill=tk.X, padx=5, pady=2)
    inner_window.gate_category_combo.bind("<<ComboboxSelected>>", 
        inner_window.update_gate_list)

    ttk.Label(gate_frame, text="选择门:").pack(anchor=tk.W, padx=5, pady=2)
    inner_window.gate_var = tk.StringVar(value="H")
    inner_window.gate_combo = ttk.Combobox(gate_frame, 
        textvariable=inner_window.gate_var, 
        values=["H", "X", "Y", "Z", "S", "T", "RX", "RY", "RZ"], 
        width=15, state="readonly")
    inner_window.gate_combo.pack(fill=tk.X, padx=5, pady=2)
    inner_window.gate_combo.bind("<<ComboboxSelected>>", inner_window.angle_input)

    inner_window.angle_frame = ttk.LabelFrame(gate_frame, text="旋转角度设置")
    inner_window.angle_frame.pack(fill=tk.X, padx=5, pady=5)
    inner_window.angle_frame.pack_forget()
    ttk.Label(inner_window.angle_frame, text="角度值:").grid(row=0, column=0, 
                                                          padx=5, pady=3, sticky=tk.W)
    inner_window.angle_entry = ttk.Entry(inner_window.angle_frame, width=10)
    inner_window.angle_entry.insert(0, "θ")
    inner_window.angle_entry.grid(row=0, column=1, padx=5, pady=3)

    inner_window.angle_preset_combo = ttk.Combobox(inner_window.angle_frame, 
        values=["π/4", "π/2", "π", "θ", "φ"], width=10, state="readonly")
    inner_window.angle_preset_combo.grid(row=1, column=0, columnspan=2, padx=5, pady=3)
    inner_window.angle_preset_combo.bind("<<ComboboxSelected>>", 
        lambda e: inner_window.set_angle(inner_window.angle_preset_combo.get()))
    inner_window.angle_tip = ttk.Label(inner_window.angle_frame, 
        text="支持符号输入", foreground="green")
    inner_window.angle_tip.grid(row=2, column=0, columnspan=2, padx=5, pady=2, sticky=tk.W)

def create_circuit_canvas(inner_window):
    circuit_container = ttk.LabelFrame(inner_window.middle_part, text="量子线路图")
    circuit_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    scale_frame = ttk.Frame(circuit_container)
    scale_frame.pack(side=tk.TOP, fill=tk.X, padx=5, pady=2)
    ttk.Label(scale_frame, text="缩放:").pack(side=tk.LEFT, padx=5)
    ttk.Button(scale_frame, text="缩小", command=inner_window.scale_down).pack(side=tk.LEFT, padx=2)
    ttk.Button(scale_frame, text="放大", command=inner_window.scale_up).pack(side=tk.LEFT, padx=2)
    inner_window.scale_label = ttk.Label(scale_frame, text=f"当前倍率: 0.75x")
    inner_window.scale_label.pack(side=tk.LEFT, padx=5)

    canvas_frame = ttk.Frame(circuit_container)
    canvas_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    circuit_xscroll = ttk.Scrollbar(canvas_frame, orient=tk.HORIZONTAL)
    circuit_xscroll.pack(side=tk.BOTTOM, fill=tk.X)
    circuit_yscroll = ttk.Scrollbar(canvas_frame, orient=tk.VERTICAL)
    circuit_yscroll.pack(side=tk.RIGHT, fill=tk.Y)

    inner_window.circuit_canvas = tk.Canvas(canvas_frame, 
        bg="white", bd=2, relief=tk.SUNKEN, 
        xscrollcommand=circuit_xscroll.set, 
        yscrollcommand=circuit_yscroll.set, height=int(inner_window.screen_height * 0.3))
    inner_window.circuit_canvas.pack(fill=tk.BOTH, expand=True)
    inner_window.circuit_canvas.bind("<MouseWheel>", inner_window._on_mousewheel)
    circuit_xscroll.config(command=inner_window.circuit_canvas.xview)
    circuit_yscroll.config(command=inner_window.circuit_canvas.yview)

def create_evolution_formula(inner_window):
    formula_container = ttk.LabelFrame(inner_window.middle_part, text="演化公式")
    formula_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    formula_btn_frame = ttk.Frame(formula_container)
    formula_btn_frame.pack(fill=tk.X, padx=5, pady=3)
    ttk.Button(formula_btn_frame, text="查看完整演化公式", 
        command=inner_window.open_formula).pack(side=tk.LEFT, padx=5)
    inner_window.formula_status = ttk.Label(formula_btn_frame, 
                                            text="暂无公式数据", foreground="gray")
    inner_window.formula_status.pack(side=tk.LEFT, padx=10)

    inner_window.mini_formula_text = scrolledtext.ScrolledText(
        formula_container, wrap=tk.WORD, font=("Consolas", 9), height=4)
    inner_window.mini_formula_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=3)

def create_simulation_controls(inner_window):
    control_frame = ttk.LabelFrame(inner_window.middle_part, text="推演控制")
    control_frame.pack(fill=tk.X, padx=5, pady=5)
    
    inner_window.next_btn = ttk.Button(control_frame, text="下一步推演", 
        command=inner_window.next_step)
    inner_window.next_btn.grid(row=0, column=0, padx=10, pady=8, sticky="ew")
    ttk.Button(control_frame, text="重置推演", 
        command=inner_window.reset_simulation).grid(row=0, column=1, 
                                                    padx=10, pady=8, sticky="ew")

def create_notebook_tabs(inner_window):
    notebook = ttk.Notebook(inner_window.right_part)
    notebook.pack(fill=tk.BOTH, expand=True)
    
    log_frame = ttk.Frame(notebook)
    notebook.add(log_frame, text="推演日志")
    log_btn_frame = ttk.Frame(log_frame)
    log_btn_frame.pack(fill=tk.X, padx=5, pady=2)
    ttk.Button(log_btn_frame, text="查看完整日志", 
        command=inner_window.open_log).pack(side=tk.LEFT, padx=5)
    inner_window.result_text = scrolledtext.ScrolledText(log_frame, 
        wrap=tk.WORD, font=("Consolas", 10))
    inner_window.result_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=3)
    
    qasm_frame = ttk.Frame(notebook)
    notebook.add(qasm_frame, text="QASM脚本")
    qasm_btn_frame = ttk.Frame(qasm_frame)
    qasm_btn_frame.pack(fill=tk.X, padx=5, pady=2)
    
    inner_window.qasm_refresh_btn = ttk.Button(qasm_btn_frame, text="🔄", 
        command=inner_window.update_qasm, width=2)
    inner_window.qasm_refresh_btn.pack(side=tk.LEFT, padx=2)
    inner_window.qasm_copy_btn = ttk.Button(qasm_btn_frame, text="📋", 
        command=inner_window.copy_qasm, width=2)
    inner_window.qasm_copy_btn.pack(side=tk.LEFT, padx=2)
    inner_window.qasm_run_btn = ttk.Button(qasm_btn_frame, text="▶", 
        command=inner_window.run_qasm, width=2)
    inner_window.qasm_run_btn.pack(side=tk.LEFT, padx=2)

    inner_window.qasm_readonly_var = tk.BooleanVar(value=True)
    inner_window.qasm_readonly_cb = ttk.Checkbutton(qasm_btn_frame, 
        text="只读", variable=inner_window.qasm_readonly_var, 
        command=inner_window.toggle_qasm_readonly)
    inner_window.qasm_readonly_cb.pack(side=tk.RIGHT, padx=5)

    inner_window.qasm_text = scrolledtext.ScrolledText(qasm_frame, 
        wrap=tk.WORD, font=("Consolas", 10))
    inner_window.qasm_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=3)
    inner_window.qasm_text.config(state=tk.DISABLED)

def create_system_status(inner_window):
    status_frame = ttk.LabelFrame(inner_window.right_part, text="系统状态")
    status_frame.pack(fill=tk.X, padx=5, pady=5)
    
    inner_window.step_label = ttk.Label(status_frame, text="当前步骤：0")
    inner_window.step_label.pack(anchor=tk.W, padx=5, pady=2)
    inner_window.state_dim_label = ttk.Label(status_frame, text="状态向量维度：0×1")
    inner_window.state_dim_label.pack(anchor=tk.W, padx=5, pady=2)
    
    inner_window.symbolic_label = ttk.Label(status_frame, text="符号计算：已启用")
    inner_window.symbolic_label.pack(anchor=tk.W, padx=5, pady=2)
    inner_window.symbolic_var = tk.BooleanVar(value=inner_window.use_symbolic)
    inner_window.symbolic_cb = ttk.Checkbutton(status_frame, text="启用符号计算", 
        variable=inner_window.symbolic_var, command=inner_window.toggle_symbol)
    inner_window.symbolic_cb.pack(anchor=tk.W, padx=5, pady=2)

def build_inner_window_gui(inner_window):
    setup_style(inner_window)
    setup_screen_size(inner_window)
    create_main_layout(inner_window)
    
    create_qubit_config(inner_window)
    create_init_state(inner_window)
    create_bit_select(inner_window)
    create_add_gate_button(inner_window)
    create_gate_library(inner_window)
    
    create_circuit_canvas(inner_window)
    create_evolution_formula(inner_window)
    create_simulation_controls(inner_window)
    
    create_notebook_tabs(inner_window)
    create_system_status(inner_window)