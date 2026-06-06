from reportlab.lib import styles
from reportlab.platypus import Paragraph, Spacer, Preformatted
import matplotlib.pyplot as plt
import numpy as np
import sympy as sp
from PIL import Image
from qiskit.visualization import circuit_drawer
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
import tkinter as tk
from io import BytesIO
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Image, PageBreak, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics

class PDF_Inner:    
    def export_report(self):
        try:
            chineseFont = self.registerChineseFont()
            doc, story, styles = self.createPdfDocument(chineseFont)
            self.addReportHeader(story, styles, chineseFont)
            self.addGateSequenceTable(story, styles, chineseFont)
            tempFiles = self.addEvolutionFormulas(story, chineseFont)
            self.addDeductionLog(story, chineseFont)
            self.addFinalQuantumState(story, chineseFont)
            self.addProbabilityDistribution(story, tempFiles, chineseFont)
            self.addDensityMatrix(story, tempFiles, chineseFont)
            self.addBlochSphere(story, tempFiles, chineseFont)
            self.addQuantumCircuitImage(story, tempFiles, chineseFont)
            self.addQasmCode(story, styles, chineseFont)
            self.buildPdfAndCleanup(doc, story, tempFiles)
        except Exception as e:
            self.result_text.insert(tk.END, f"PDF 生成失败: {e}\n")
            raise

    def registerChineseFont(self):
        try:
            fontPath = r"C:\Windows\Fonts\simsun.ttc"
            pdfmetrics.registerFont(TTFont("SimSun", fontPath))
            return "SimSun"
        except Exception:
            try:
                pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
                return 'STSong-Light'
            except Exception:
                return None

    def createPdfDocument(self, chineseFont):
        filename = "Quantum_Full_Report.pdf"
        doc = SimpleDocTemplate(filename, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        ParagraphStyle(
            name="ChineseStyle",
            parent=styles["Normal"],
            fontName=chineseFont if chineseFont else styles["Normal"].fontName,
            fontSize=11,
            leading=14
        )
        ParagraphStyle(
            name="TitleStyle",
            parent=styles["Heading1"],
            fontName=chineseFont if chineseFont else styles["Heading1"].fontName,
            fontSize=18,
            leading=22,
            spaceAfter=10
        )
        ParagraphStyle(
            name="CodeStyle",
            parent=styles["Normal"],
            fontName="Courier",
            fontSize=9,
            leading=11,
            leftIndent=10,
            rightIndent=10,
            spaceAfter=6
        )
        return doc, story, styles

    def addReportHeader(self, story, styles):
        story.append(Paragraph("量子线路实验报告", styles["TitleStyle"]))
        story.append(Spacer(1, 0.2 * inch))
        story.append(Paragraph("生成时间：" + datetime.now().strftime\
            ("%Y-%m-%d %H:%M:%S"), styles["ChineseStyle"]))
        story.append(Paragraph(f"量子比特数：{self.num_qubits}", styles["ChineseStyle"]))
        initStateStr = "".join([str(v.get()) for v in \
            getattr(self, "init_state_vars", [])[:self.num_qubits]])
        story.append(Paragraph(f"初始各比特态（逐位，从比特0到比特\
            {self.num_qubits-1}）： |{initStateStr}⟩", styles["ChineseStyle"]))
        story.append(Spacer(1, 0.15 * inch))

    def addGateSequenceTable(self, story, styles, chineseFont):
        if hasattr(self, "steps") and self.steps:
            tblData = [["步骤", "门", "目标", "控制1", "控制2", "角度(符号)"]]
            for idx, st in enumerate(self.steps, start=1):
                angle = ""
                if st.get("angle_sym") is not None:
                    try:
                        angle = sp.latex(st["angle_sym"])
                    except:
                        angle = str(st["angle_sym"])
                tblData.append([str(idx), st.get("gate", ""), str(st.get("target", "")),
                                str(st.get("ctrl1", "")), str(st.get("ctrl2", "")), angle])
            t = Table(tblData, colWidths=[0.6*inch, 1.2*inch, 
                                          0.7*inch, 0.8*inch, 0.8*inch, 1.6*inch])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                ('FONTNAME', (0,0), (-1,-1), chineseFont if chineseFont else 'Helvetica'),
                ('FONTSIZE', (0,0), (-1,-1), 9),
            ]))
            story.append(Paragraph("门序列（按添加顺序）", styles["TitleStyle"]))
            story.append(t)
        else:
            story.append(Paragraph("门序列：暂无。请先初始化并添加量子门。", \
                    styles["ChineseStyle"]))
        story.append(PageBreak())

    def addEvolutionFormulas(self, story):
        tempFiles = []
        try:
            def convertPng(text, outPath, figsize=(10, 1.2), dpi=200):
                fig = plt.figure(figsize=figsize, dpi=dpi)
                ax = fig.add_subplot(111)
                ax.axis('off')
                ax.text(0.01, 0.5, text, fontsize=14, ha='left', va='center', 
                        math_fontfamily='cm', usetex=False)
                fig.savefig(outPath, bbox_inches='tight', dpi=dpi, facecolor='white')
                plt.close(fig)
            story.append(Paragraph("一、量子态演化公式（图片）", styles["TitleStyle"]))
            story.append(Spacer(1, 0.1 * inch))
            formulaTexts = getattr(self, "formula_texts", [])
            if formulaTexts:
                for idx, ft in enumerate(formulaTexts):
                    fname = f"formula_step_{idx+1}.png"
                    convertPng(ft, fname)
                    tempFiles.append(fname)
                    story.append(Image(fname, width=6.5*inch, height=0.9*inch))
                    story.append(Spacer(1, 0.08 * inch))
            else:
                story.append(Paragraph("无演化公式图片（请先生成演化公式）", 
                    styles["ChineseStyle"]))
        except Exception as e:
            story.append(Paragraph(f"渲染演化公式失败：{str(e)}", styles["ChineseStyle"]))
        story.append(PageBreak())
        return tempFiles

    def addDeductionLog(self, story):
        story.append(Paragraph("二、推演日志", styles["TitleStyle"]))
        story.append(Spacer(1, 0.1 * inch))
        try:
            logContent = self.result_text.get("1.0", tk.END)
            for line in logContent.splitlines():
                story.append(Paragraph(line or " ", styles["ChineseStyle"]))
        except Exception:
            story.append(Paragraph("无法获取推演日志内容。", styles["ChineseStyle"]))
        story.append(PageBreak())

    def addFinalQuantumState(self, story):
        story.append(Paragraph("三、最终量子态（符号化表示）", styles["TitleStyle"]))
        story.append(Spacer(1, 0.1 * inch))
        try:
            finalState = self.format_state()
            story.append(Paragraph(finalState.replace\
                (r'\rangle', '⟩').replace(r'\langle', '⟨'), styles["ChineseStyle"]))
        except Exception:
            story.append(Paragraph(str(self.state_vector), styles["ChineseStyle"]))
        story.append(PageBreak())

    def addProbabilityDistribution(self, story, tempFiles):
        story.append(Paragraph("四、测量概率分布", styles["TitleStyle"]))
        story.append(Spacer(1, 0.1 * inch))
        try:
            vec = self.state_vector
            if vec.free_symbols:
                story.append(Paragraph("当前量子态含符号，\
                    无法生成数值概率分布图。", styles["ChineseStyle"]))
            else:
                probs = []
                labels = []
                for i in range(len(vec)):
                    amp = complex(vec[i, 0])
                    prob = abs(amp) ** 2
                    probs.append(prob)
                    labels.append(f"|{format(i, '0'+str(self.num_qubits)+'b')}>")
                fig = plt.figure(figsize=(6, 3))
                ax = fig.add_subplot(111)
                ax.bar(labels, probs)
                ax.set_title("Measurement Probability")
                ax.set_ylabel("Probability")
                plt.xticks(rotation=45)
                probImg = "prob_temp.png"
                fig.tight_layout()
                fig.savefig(probImg, dpi=150)
                plt.close(fig)
                tempFiles.append(probImg)
                story.append(Image(probImg, width=5*inch, height=3*inch))
        except Exception as e:
            story.append(Paragraph(f"生成概率分布失败：{e}", styles["ChineseStyle"]))
        story.append(PageBreak())

    def addDensityMatrix(self, story, tempFiles):
        story.append(Paragraph("五、密度矩阵热力图", styles["TitleStyle"]))
        story.append(Spacer(1, 0.1 * inch))
        try:
            if self.state_vector.free_symbols:
                story.append(Paragraph("符号态无法生成密度矩阵热力图。", styles["ChineseStyle"]))
            else:
                rho = self.state_vector * self.state_vector.T.conjugate()
                rhoNp = np.array(rho.evalf(), dtype=complex)
                fig2 = plt.figure(figsize=(4, 4))
                ax2 = fig2.add_subplot(111)
                im = ax2.imshow(np.abs(rhoNp), interpolation='nearest')
                fig2.colorbar(im, ax=ax2, fraction=0.046, pad=0.04)
                ax2.set_title("Density Matrix |ρ|")
                rhoImg = "rho_temp.png"
                fig2.tight_layout()
                fig2.savefig(rhoImg, dpi=150)
                plt.close(fig2)
                tempFiles.append(rhoImg)
                story.append(Image(rhoImg, width=4*inch, height=4*inch))
        except Exception as e:
            story.append(Paragraph(f"生成密度矩阵热力图失败：{e}", styles["ChineseStyle"]))
        story.append(PageBreak())

    def addBlochSphere(self, story, tempFiles):
        story.append(Paragraph("六、Bloch 球表示（每个单比特的约化态）", styles["TitleStyle"]))
        story.append(Spacer(1, 0.1 * inch))
        try:
            if self.state_vector.free_symbols:
                story.append(Paragraph("当前量子态含符号，\
                    无法数值化绘制 Bloch 球。", styles["ChineseStyle"]))
                return
            psi = self.state_vector
            rhoFull = np.array((psi * psi.T.conjugate()).evalf(), dtype=complex)
            dim = 2 ** self.num_qubits
            def partialTraceNumeric(rhoFullNp, target, totalQubits):
                rhoRed = np.zeros((2,2), dtype=complex)
                for i in range(dim):
                    for j in range(dim):
                        bi = format(i, f"0{totalQubits}b")
                        bj = format(j, f"0{totalQubits}b")
                        keep = True
                        for k in range(totalQubits):
                            if k != target and bi[k] != bj[k]:
                                keep = False
                                break
                        if keep:
                            row = int(bi[target])
                            col = int(bj[target])
                            rhoRed[row, col] += rhoFullNp[i, j]
                return rhoRed
            blochFiles = []
            for q in range(self.num_qubits):
                rhoQNp = partialTraceNumeric(rhoFull, q, self.num_qubits)
                figB = plt.figure(figsize=(3.6, 3.6))
                ax = figB.add_subplot(111, projection='3d')
                u = np.linspace(0, 2*np.pi, 60)
                v = np.linspace(0, np.pi, 60)
                x = np.outer(np.cos(u), np.sin(v))
                y = np.outer(np.sin(u), np.sin(v))
                z = np.outer(np.ones(np.size(u)), np.cos(v))
                ax.plot_surface(x, y, z, alpha=0.08, linewidth=0)
                sigmaX = np.array([[0,1],[1,0]], dtype=complex)
                sigmaY = np.array([[0,-1j],[1j,0]], dtype=complex)
                sigmaZ = np.array([[1,0],[0,-1]], dtype=complex)
                rx = np.real(np.trace(rhoQNp @ sigmaX))
                ry = np.real(np.trace(rhoQNp @ sigmaY))
                rz = np.real(np.trace(rhoQNp @ sigmaZ))
                norm = np.sqrt(rx*rx + ry*ry + rz*rz)
                ax.plot([-1,1],[0,0],[0,0], color='black', linewidth=1)
                ax.plot([0,0],[-1,1],[0,0], color='black', linewidth=1)
                ax.plot([0,0],[0,0],[-1,1], color='black', linewidth=1)
                if norm > 1e-8:
                    ax.quiver(0, 0, 0, rx, ry, rz, 
                              length=norm, normalize=False, 
                              linewidth=2, color='red', 
                              arrow_length_ratio=0.2 / norm if norm > 0.1 else 0.5)
                    ax.text(rx*1.1, ry*1.1, rz*1.1, 
                            f"({rx:.2f},{ry:.2f},{rz:.2f})", 
                            fontsize=8, color='red')
                else:
                    ax.scatter([0], [0], [0], color='red', s=50)
                    ax.text(0.1, 0.1, 0.1, "zero", fontsize=8, color='red')
                ax.set_xlim([-1,1])
                ax.set_ylim([-1,1])
                ax.set_zlim([-1,1])
                ax.set_xticks([-1,0,1])
                ax.set_yticks([-1,0,1])
                ax.set_zticks([-1,0,1])
                ax.set_xlabel('X')
                ax.set_ylabel('Y')
                ax.set_zlabel('Z')
                ax.set_title(f"Qubit {q}")
                blochFname = f"bloch_q{q}.png"
                figB.tight_layout()
                figB.savefig(blochFname, dpi=150)
                plt.close(figB)
                tempFiles.append(blochFname)
                blochFiles.append(blochFname)
            for i in range(0, len(blochFiles), 2):
                row = []
                row.append(Image(blochFiles[i], width=3*inch, height=3*inch))
                if i+1 < len(blochFiles):
                    row.append(Image(blochFiles[i+1], width=3*inch, height=3*inch))
                else:
                    row.append(Spacer(1, 3*inch))
                t = Table([[row[0], row[1]]], colWidths=[3*inch, 3*inch])
                t.setStyle(TableStyle([('ALIGN',(0,0),(-1,-1),'CENTER')]))
                story.append(t)
                story.append(Spacer(1, 0.15 * inch))
        except Exception as e:
            story.append(Paragraph(f"Bloch 球生成失败：{e}", styles["ChineseStyle"]))
        story.append(PageBreak())

    def addQuantumCircuitImage(self, story, tempFiles):
        story.append(Paragraph("七、量子线路图", styles["TitleStyle"]))
        story.append(Spacer(1, 0.1 * inch))
        try:
            if getattr(self, "circuit", None) is not None:
                buf = BytesIO()
                fig = circuit_drawer(self.circuit, output='mpl', style='clifford',
                                    scale=max(0.6, min(1.2, getattr(self,'circuit_scale',0.75))),
                                    fold=max(20, int(self.screen_width/100)))
                fig.savefig(buf, format='png', bbox_inches='tight', dpi=150)
                buf.seek(0)
                circImgFile = "circuit_temp.png"
                with open(circImgFile, "wb") as f:
                    f.write(buf.getbuffer())
                buf.close()
                tempFiles.append(circImgFile)
                story.append(Image(circImgFile, width=6.5*inch, height=2.5*inch))
            else:
                story.append(Paragraph("线路为空，未找到可绘制的 Qiskit 电路。", 
                    styles["ChineseStyle"]))
        except Exception as e:
            story.append(Paragraph(f"量子线路绘制失败：{e}", styles["ChineseStyle"]))
        story.append(PageBreak())

    def addQasmCode(self, story, styles):
        story.append(Paragraph("八、QASM 代码", styles["TitleStyle"]))
        story.append(Spacer(1, 0.1 * inch))
        try:
            qasmStr = self.generate_qasm()
            if qasmStr:
                story.append(Preformatted(qasmStr, styles["CodeStyle"], maxLineLength=80))
            else:
                story.append(Paragraph("无 QASM 代码（线路为空）", styles["ChineseStyle"]))
        except Exception as e:
            story.append(Paragraph(f"导出 QASM 代码失败：{e}", styles["ChineseStyle"]))

    def buildPdfAndCleanup(self, doc, story, tempFiles):
        import os
        doc.build(story)
        for f in tempFiles:
            try:
                if os.path.exists(f):
                    os.remove(f)
            except Exception:
                pass
        self.result_text.insert(tk.END, f"PDF报告生成完成：\
            {os.path.abspath('Quantum_Full_Report.pdf')}\n")