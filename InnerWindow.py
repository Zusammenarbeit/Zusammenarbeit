import sympy as sp
import threading
import tkinter as tk
from tkinter import ttk
from gui_inner import build_inner_window_gui
from qasm_inner import QasmManager
from circuit_draw_inner import CircuitDrawer
from formula_render_inner import FormulaRenderer
from quantum_kernel import QuantumKernel
from quantum_analysis_kernel import QuantumAnalysisKernel
from pdf_inner import PDF_Inner
from file_manage_inner import FileManager
from render_collection import CollectionRenderer
from symbol_index_tip import SymbolIndexTip
from log_manage import LogManager
from status_inner import StatusInner
from gate_parameter_manage import GateParameterManager

try:
    from qiskit import qasm2
    HAS_QASM2 = True
except ImportError:
    HAS_QASM2 = False

try:
    from qiskit import qasm3
    HAS_QASM3 = True
except ImportError:
    HAS_QASM3 = False

class InnerWindow(ttk.Frame):
    def __init__(self, master, num_qubits=2, on_modified=None, main_app=None,**kwargs):
        super().__init__(master, **kwargs)
        self.master = master
        self.root = self.winfo_toplevel()
        self.main_app = main_app
        self.tab_frame = master
        self.num_qubits = 2
        self.max_qubits = 8
        self.circuit = None
        self.current_step = 0
        self.steps = []
        self.state_vector = None
        self.initial_qubit_states = [0] * self.max_qubits
        self.use_symbolic = True
        self.angle_symbols = {}
        self.analysis_cache = None
        self.circuit_scale = 0.75
        self.min_scale = 0.6
        self.max_scale = 1.2
        self.angle_presets = ["π/4", "π/2", "π", "3π/2", "2π", "-π/4", "-π/2",
                          "sin(π/3)", "cos(π/4)", "θ", "φ", "α",
                          "β", "γ", "ψ", "ω", "λ", "μ","ξ", "ρ", "σ", "τ", "υ", "χ", "ζ"]
        self.formula_images = []
        self.formula_texts = []
        self.formula_window = None
        self.log_window = None
        self.full_log_text = ""
        self.gate_categories = {
         "单比特门": ["H", "X", "Y", "Z", "S", "T",
              "RX", "RY", "RZ"],
         "双比特门": ["CNOT", "CY", "CZ", "SWAP", "CRX", "CRY", "CRZ","CU1"],
         "三比特门": ["Toffoli(CCX)"]
     }
        self.all_gates = sum(self.gate_categories.values(), [])
        self.render_lock = threading.Lock()
        self.original_circuit_size = None
        self.filepath = None
        self.modified = False
        self.on_modified = on_modified
        build_inner_window_gui(self)
        self.qasm_mgr = QasmManager(self)
        self.circuit_drawer = CircuitDrawer(self)
        self.formula_renderer = FormulaRenderer(self)
        self.analysis_kernel = QuantumAnalysisKernel(self)
        self.quantum_kernel = QuantumKernel(self)
        self.pdf_inner = PDF_Inner(self)
        self.file_manager = FileManager(self)
        self.render_collection = CollectionRenderer(self)
        self.symbol_index_tip = SymbolIndexTip()
        self.log_manager = LogManager()
        self.status_inner = StatusInner(self.root, on_modified=self.set_modified)
        self.gate_parameter_manager = GateParameterManager()
        self.qubit_num_update()
        self.symbolic_label.config(text=f"符号计算：\
            {'已启用' if self.use_symbolic else '已禁用'}")
        self.qasm_script = ""
        self.qasm_window = None
        self.qasm_window_readonly_var = None
        self.update_qasm()
        self.tooltip = None
        self.redraw_pending = False
        self.redraw_job = None
        self._redraw_delay = 80
        self.is_closing = False
        self.is_running_step = False
        self.formula_job = None
        self.init_circuit()

    def open_circuit(self):
        self.circuit_drawer.open_circuit()

    def save(self):
        self.file_manager.save()

    def save_as(self):
        self.file_manager.save_as()

    def create_symbol(self, name):
        self.symbol_index_tip.create_symbol(name)

    def toggle_symbol(self):
        self.symbol_index_tip.toggle_symbol()

    def show_tooltip(self, widget, text):
        self.symbol_index_tip.show_tooltip(widget, text)

    def hide_tooltip(self):
        self.symbol_index_tip.hide_tooltip()

    def update_qasm(self):
        self.qasm_mgr.update_qasm()

    def copy_qasm(self):
        self.qasm_mgr.copy_qasm()

    def run_qasm(self):
        self.qasm_mgr.run_qasm()

    def toggle_qasm_readonly(self):
        self.qasm_mgr.toggle_qasm_readonly()

    def import_qasm(self, filepath=None):
        self.qasm_mgr.import_qasm(filepath)

    def export_qasm(self):
        self.qasm_mgr.export_qasm()

    def request_redraw(self):
        self.circuit_drawer.request_redraw()

    def perform_redraw(self):
        self.circuit_drawer.perform_redraw()

    def draw_circuit(self):
        self.circuit_drawer.draw_circuit()

    def scale_up(self):
        self.circuit_drawer.scale_up()

    def scale_down(self):
        self.circuit_drawer.scale_down()

    def on_mousewheel(self, event):
        self.circuit_drawer.on_mousewheel(event)

    def init_circuit(self):
        self.quantum_kernel.init_circuit()

    def format_state(self):
        return self.quantum_kernel.format_state()

    def remove_global_phase(self):
        self.quantum_kernel.remove_global_phase()

    def pow_to_exp(self, expr):
        return self.quantum_kernel.pow_to_exp(expr)
    
    def sympy_to_matplotlib(self, expr):
        return self.quantum_kernel.sympy_to_matplotlib(expr)

    def sanitize_latex(self, latex_str):
        return self.quantum_kernel.sanitize_latex(latex_str)

    def get_matrix_symbolic(self, gate_name, angle_sym=None):
        return self.quantum_kernel.get_matrix_symbolic(gate_name, angle_sym)
    
    def get_gate_matrix(self, gate_str, target, ctrl1=None, ctrl2=None, angle_sym=None):
        return self.quantum_kernel.get_gate_matrix(gate_str, target, ctrl1, ctrl2, angle_sym)

    def reset_step(self, step_num):
        self.quantum_kernel.reset_step(step_num)

    def render_formula(self):
        self.render_collection.render_formula()
    
    def analysis(self):
        self.analysis_kernel.analysis()

    def analyzeBasisState(self):
        self.analysis_kernel.analyzeBasisState()

    def analyzeMeasurementProb(self):
        self.analysis_kernel.analyzeMeasurementProb()

    def analyzeQuantumEntanglement(self):
        self.analysis_kernel.analyzeQuantumEntanglement()

    def setupSchmidtAnalysis(self):
        self.analysis_kernel.setupSchmidtAnalysis()

    def updateSchmidt(self, graph_frame):
        self.analysis_kernel.updateSchmidt(graph_frame)

    def renderDensityMat(self):
        self.analysis_kernel.renderDensityMat()

    def partialTraceSingle(self, rho_full, target, total_qubits, dim):
        return self.analysis_kernel.partialTraceSingle(rho_full, target, total_qubits, dim)

    def renderBlochSphere(self):
        self.analysis_kernel.renderBlochSphere()
    
    def onBlochMousewheel(self, event):
        self.analysis_kernel.onBlochMousewheel(event)

    def bell_state(self):
        self.quantum_kernel.bell_state()

    def parse_angles(self, qasm_str):
        return self.gate_parameter_manager.parse_angles(qasm_str)

    def angle_symbolic(self, angle_str):
        return self.gate_parameter_manager.angle_symbolic(angle_str)

    def angle_expression(self, expr_str):
        return self.gate_parameter_manager.angle_expression(expr_str)

    def gate_addition(self):
        self.quantum_kernel.gate_addition()

    def validateCircuitInitialized(self):
        self.gate_parameter_manager.validateCircuitInitialized()

    def parseGateParameters(self):
        self.gate_parameter_manager.parseGateParameters()

    def validateGateParameters(self, gate_name, target, ctrl1, ctrl2):
        self.gate_parameter_manager.validateGateParameters(gate_name, target, ctrl1, ctrl2)

    def executeQuantumGate(self, gate_name, target, ctrl1, ctrl2):
        self.gate_parameter_manager.executeQuantumGate(gate_name, target, ctrl1, ctrl2)

    def buildGateLogInfo(self, gate_name, target, ctrl1, ctrl2, angle_sym):
        return self.gate_parameter_manager.buildGateLogInfo\
            (gate_name, target, ctrl1, ctrl2, angle_sym)

    def updateCircuitState(self, gate_name, target, ctrl1, ctrl2, angle_sym):
        self.gate_parameter_manager.updateCircuitState(gate_name, target, ctrl1, ctrl2, angle_sym)

    def export_report(self):
        self.pdf_inner.export_report()

    def registerChineseFont(self):
        self.pdf_inner.registerChineseFont()

    def createPdfDocument(self, chineseFont):
        self.pdf_inner.createPdfDocument(chineseFont)

    def addReportHeader(self, story, styles):
        self.pdf_inner.addReportHeader(story, styles)

    def addGateSequenceTable(self, story, styles, chineseFont):
        self.pdf_inner.addGateSequenceTable(story, styles, chineseFont)

    def addEvolutionFormulas(self, story):
        self.pdf_inner.addEvolutionFormulas(story)

    def addDeductionLog(self, story):
        self.pdf_inner.addDeductionLog(story)

    def addFinalQuantumState(self, story):
        self.pdf_inner.addFinalQuantumState(story)

    def addProbabilityDistribution(self, story, tempFiles):
        self.pdf_inner.addProbabilityDistribution(story, tempFiles)

    def addDensityMatrix(self, story, tempFiles):
        self.pdf_inner.addDensityMatrix(story, tempFiles)

    def addBlochSphere(self, story, tempFiles):
        self.pdf_inner.addBlochSphere(story, tempFiles)

    def addQuantumCircuitImage(self, story, tempFiles):
        self.pdf_inner.addQuantumCircuitImage(story, tempFiles)

    def addQasmCode(self, story, styles):
        self.pdf_inner.addQasmCode(story, styles)

    def buildPdfAndCleanup(self, doc, story, tempFiles):
        self.pdf_inner.buildPdfAndCleanup(doc, story, tempFiles)
    
    def detect_entanglement(self):
        return self.analysis_kernel.detect_entanglement()

    def next_step(self):
        self.circuit_drawer.next_step()

    def undo_gate(self):
        self.circuit_drawer.undo_gate()

    def validateUndo(self):
        self.circuit_drawer.validateUndo()

    def rebuildQuantumCircuit(self):
        self.circuit_drawer.rebuildQuantumCircuit()

    def updateUndoUI(self, last_step):
        self.circuit_drawer.updateUndoUI(last_step)

    def canvas_scroll(self, event):
        self.render_collection.canvas_scroll(event)

    def close_formula(self):
        self.render_collection.close_formula()

    def refresh_formula(self):
        self.render_collection.refresh_formula()

    def set_angle(self, angle_str):
        self.gate_parameter_manager.set_angle(angle_str)

    def qubit_num_update(self):
        self.status_inner.qubit_num_update()

    def clear_circuit(self):
        self.circuit_drawer.clear_circuit()

    def reset_simulation(self):
        self.circuit_drawer.reset_simulation()

    def window_resize(self, event):
        self.formula_renderer.window_resize(event)

    def update_miniformula(self, text):
        self.formula_renderer.update_miniformula(text)

    def close_log(self):
        self.log_manager.close_log()

    def clear_full_log(self):
        self.log_manager.clear_full_log()

    def update_gate_list(self):
        self.qasm_mgr.update_gate_list()

    def angle_input(self):
        self.symbol_index_tip.angle_input()

    def on_closing(self):
        self.status_inner.on_closing()

    def set_modified(self, modified=True):
        self.status_inner.set_modified(modified)

    def update_qasm(self):
        self.qasm_mgr.update_qasm()

    def copy_qasm(self):
        self.qasm_mgr.copy_qasm()

    def run_qasm(self):
        self.qasm_mgr.run_qasm()

    def toggle_qasm_readonly(self):
        self.qasm_mgr.toggle_qasm_readonly()

    def import_qasm(self, filepath=None):
        self.qasm_mgr.import_qasm(filepath)

    def export_qasm(self):
        self.qasm_mgr.export_qasm()

    def rebuild_steps(self, angle_strings=None):
        self.circuit_drawer.rebuild_steps(angle_strings)

    def parseAngleSymbol(self, idx, angle_strings, gate):
        return self.symbol_index_tip.parseAngleSymbol(idx, angle_strings, gate)

    def getQubitIndex(self, qubit):
        return self.circuit.find_bit(qubit).index

    def processGateByType(self, gate_name, qargs, angle_sym):
        self.qasm_mgr.processGateByType(gate_name, qargs, angle_sym)

    def processSingleQubitGate(self, qargs, gate_str):
        self.qasm_mgr.processSingleQubitGate(qargs, gate_str)

    def processRotationGate(self, qargs, gate_name, angle_sym):
        self.qasm_mgr.processRotationGate(qargs, gate_name, angle_sym)

    def processControlGate(self, qargs, gate_str):
        self.qasm_mgr.processControlGate(qargs, gate_str)

    def processControlledRotation(self, qargs, gate_name, angle_sym):
        self.qasm_mgr.processControlledRotation(qargs, gate_name, angle_sym)

    def processToffoliGate(self, qargs):
        self.qasm_mgr.processControlGate(qargs, 'Toffoli(CCX)')

    def addGateToSteps(self, gate_str, target, ctrl1, ctrl2, angle_sym):
        self.qasm_mgr.addGateToSteps(gate_str, target, ctrl1, ctrl2, angle_sym)

    def get_default_save_info(self):
        return self.qasm_mgr.get_default_save_info()

    def render_formula(self):
        self.formula_renderer.render_formula()
        
    def open_formula(self):
        self.formula_renderer.open_formula()

    def open_log(self):
        self.log_manager.open_log()

    def open_analysis(self):
        self.analysis_kernel.open_analysis()

    def __del__(self):
        try:
            import time
            time.sleep(0.1)
            if hasattr(self, 'root') and self.root.winfo_exists():
                self.root.after(0, self.root.destroy)
        except:
            pass