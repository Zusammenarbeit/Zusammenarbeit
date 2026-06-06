from qiskit.circuit import QuantumCircuit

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


class QasmLoader:
    @staticmethod
    def load_qasm_string(qasm_str):
        lines = qasm_str.splitlines()
        version = QasmLoader.parse_qasm_version(lines)
        load_strategies = {
            3.0: QasmLoader.load_qasm3,
            2.0: QasmLoader.load_qasm2
        }
        if version in load_strategies:
            return load_strategies[version](qasm_str)
        return QasmLoader.load_qasm_fallback(qasm_str)

    @staticmethod
    def parse_qasm_version(lines):
        for line in lines:
            line = line.strip()
            if line.startswith('OPENQASM'):
                parts = line.split()
                if len(parts) >= 2:
                    version_str = parts[1].rstrip(';')
                    try:
                        return float(version_str)
                    except ValueError:
                        pass
        return None

    @staticmethod
    def load_qasm3(qasm_str):
        if not HAS_QASM3:
            raise RuntimeError("当前 Qiskit 版本不支持 QASM 3.0，请升级 Qiskit。")
        try:
            return qasm3.loads(qasm_str)
        except Exception as e:
            raise RuntimeError(f"加载 QASM 3.0 失败: \
                {e}\n请检查 Qiskit 版本或文件语法。") from e

    @staticmethod
    def load_qasm2(qasm_str):
        if HAS_QASM2:
            try:
                return qasm2.loads(qasm_str)
            except Exception as e:
                raise RuntimeError(f"加载 QASM 2.0 失败: {e}") from e
        else:
            try:
                return QuantumCircuit.from_qasm_str(qasm_str)
            except Exception as e:
                raise RuntimeError(f"无法加载 QASM 2.0: {e}") from e

    @staticmethod
    def load_qasm_fallback(qasm_str):
        loaders = []
        if HAS_QASM3:
            loaders.append(lambda s: qasm3.loads(s))
        if HAS_QASM2:
            loaders.append(lambda s: qasm2.loads(s))
        loaders.append(lambda s: QuantumCircuit.from_qasm_str(s))

        for loader in loaders:
            try:
                return loader(qasm_str)
            except Exception:
                continue
        raise RuntimeError("无法加载 QASM：不支持的版本或语法错误")

    @staticmethod
    def load_qasm_file(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            raise RuntimeError(f"无法读取文件：{e}") from e
        return QasmLoader.load_qasm_string(content)