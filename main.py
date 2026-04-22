import sys
import os
from datetime import datetime, timedelta
import sqlite3
import pandas as pd
from fpdf import FPDF
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLabel, QStackedWidget, QLineEdit, QFormLayout, 
    QDateEdit, QTimeEdit, QTextEdit, QTableWidget, QTableWidgetItem,
    QMessageBox, QFileDialog, QScrollArea, QFrame
)
from PySide6.QtCore import Qt, QDate, QTime
from database import get_connection, init_db

class BetaoApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Controlo de Obra de Betão - Offline")
        self.resize(1000, 700)
        
        init_db()
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QHBoxLayout(self.central_widget)
        
        # Sidebar
        self.sidebar = QVBoxLayout()
        self.setup_sidebar()
        self.layout.addLayout(self.sidebar, 1)
        
        # Main Content Area
        self.stack = QStackedWidget()
        self.layout.addWidget(self.stack, 4)
        
        # Initialize Pages
        self.init_pages()
        
        # Style
        self.setStyleSheet("""
            QMainWindow { background-color: #f0f2f5; }
            QPushButton { 
                padding: 10px; font-size: 14px; border-radius: 5px; 
                background-color: #2c3e50; color: white; border: none;
                margin-bottom: 5px;
            }
            QPushButton:hover { background-color: #34495e; }
            QLabel { font-size: 16px; font-weight: bold; color: #2c3e50; }
            QLineEdit, QDateEdit, QTimeEdit, QTextEdit { 
                padding: 8px; border: 1px solid #bdc3c7; border-radius: 4px; background: white;
            }
            QTableWidget { background-color: white; border: 1px solid #bdc3c7; }
        """)

    def setup_sidebar(self):
        buttons = [
            ("Dashboard / Alertas", 0),
            ("Registo Caminhão", 1),
            ("Amostras (Provetes)", 2),
            ("Controlo Tanque", 3),
            ("Planeamento", 4),
            ("Registo de Ponto", 5),
            ("Fotos", 6),
            ("Exportar Dados", 7)
        ]
        
        title = QLabel("MENU")
        title.setAlignment(Qt.AlignCenter)
        self.sidebar.addWidget(title)
        
        for text, index in buttons:
            btn = QPushButton(text)
            btn.clicked.connect(lambda checked, i=index: self.display_page(i))
            self.sidebar.addWidget(btn)
        
        self.sidebar.addStretch()
        
        exit_btn = QPushButton("Sair")
        exit_btn.setStyleSheet("background-color: #c0392b;")
        exit_btn.clicked.connect(self.close)
        self.sidebar.addWidget(exit_btn)

    def init_pages(self):
        self.page_dashboard = self.create_dashboard_page()
        self.page_caminhao = self.create_caminhao_page()
        self.page_amostras = self.create_amostras_page()
        self.page_tanque = self.create_tanque_page()
        self.page_planeamento = self.create_planeamento_page()
        self.page_ponto = self.create_ponto_page()
        self.page_fotos = self.create_fotos_page()
        self.page_exportar = self.create_exportar_page()
        
        self.stack.addWidget(self.page_dashboard)
        self.stack.addWidget(self.page_caminhao)
        self.stack.addWidget(self.page_amostras)
        self.stack.addWidget(self.page_tanque)
        self.stack.addWidget(self.page_planeamento)
        self.stack.addWidget(self.page_ponto)
        self.stack.addWidget(self.page_fotos)
        self.stack.addWidget(self.page_exportar)

    def display_page(self, index):
        self.stack.setCurrentIndex(index)
        if index == 0: self.update_dashboard()
        if index == 2: self.update_amostras_table()

    # --- PAGE CREATION METHODS ---

    def create_dashboard_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Painel de Controlo e Alertas do Dia"))
        
        self.alerts_list = QTextEdit()
        self.alerts_list.setReadOnly(True)
        layout.addWidget(self.alerts_list)
        
        refresh_btn = QPushButton("Atualizar Alertas")
        refresh_btn.clicked.connect(self.update_dashboard)
        layout.addWidget(refresh_btn)
        
        self.update_dashboard()
        return page

    def update_dashboard(self):
        today = QDate.currentDate().toString("yyyy-MM-dd")
        conn = get_connection()
        cursor = conn.cursor()
        
        alerts = []
        # Check 7d tests
        cursor.execute("SELECT numero_amostra FROM amostras WHERE data_ensaio_7d = ?", (today,))
        for row in cursor.fetchall():
            alerts.append(f"ALERTA: Ensaio de 7 dias para amostra {row[0]}")
            
        # Check 28d tests
        cursor.execute("SELECT numero_amostra FROM amostras WHERE data_ensaio_28d = ?", (today,))
        for row in cursor.fetchall():
            alerts.append(f"ALERTA: Ensaio de 28 dias para amostra {row[0]}")
            
        conn.close()
        
        if not alerts:
            self.alerts_list.setText("Não há ensaios programados para hoje.")
        else:
            self.alerts_list.setText("\n".join(alerts))

    def create_caminhao_page(self):
        page = QWidget()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        layout = QFormLayout(content)
        
        self.c_guia = QLineEdit()
        self.c_placa = QLineEdit()
        self.c_saida = QTimeEdit(QTime.currentTime())
        self.c_chegada = QTimeEdit(QTime.currentTime())
        self.c_inicio_desc = QTimeEdit(QTime.currentTime())
        self.c_fim_desc = QTimeEdit(QTime.currentTime())
        self.c_hora_slump = QTimeEdit(QTime.currentTime())
        self.c_val_slump = QLineEdit()
        self.c_temp_bet = QLineEdit()
        self.c_temp_amb = QLineEdit()
        self.c_obs = QTextEdit()
        
        layout.addRow("Nº Guia:", self.c_guia)
        layout.addRow("Placa:", self.c_placa)
        layout.addRow("Hora Saída Central:", self.c_saida)
        layout.addRow("Hora Chegada Obra:", self.c_chegada)
        layout.addRow("Hora Início Descarga:", self.c_inicio_desc)
        layout.addRow("Hora Fim Descarga:", self.c_fim_desc)
        layout.addRow("Hora Slump:", self.c_hora_slump)
        layout.addRow("Valor Slump (mm):", self.c_val_slump)
        layout.addRow("Temp. Betão (°C):", self.c_temp_bet)
        layout.addRow("Temp. Ambiente (°C):", self.c_temp_amb)
        layout.addRow("Observações:", self.c_obs)
        
        save_btn = QPushButton("Guardar Registo")
        save_btn.clicked.connect(self.save_caminhao)
        layout.addRow(save_btn)
        
        scroll.setWidget(content)
        main_layout = QVBoxLayout(page)
        main_layout.addWidget(QLabel("Novo Registo de Caminhão"))
        main_layout.addWidget(scroll)
        return page

    def save_caminhao(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO caminhoes (numero_guia, placa_veiculo, hora_saida_central, hora_chegada_obra, 
                hora_inicio_descarga, hora_fim_descarga, hora_slump, valor_slump, temp_betao, temp_ambiente, observacoes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                self.c_guia.text(), self.c_placa.text(), self.c_saida.time().toString("HH:mm"),
                self.c_chegada.time().toString("HH:mm"), self.c_inicio_desc.time().toString("HH:mm"),
                self.c_fim_desc.time().toString("HH:mm"), self.c_hora_slump.time().toString("HH:mm"),
                float(self.c_val_slump.text() or 0), float(self.c_temp_bet.text() or 0),
                float(self.c_temp_amb.text() or 0), self.c_obs.toPlainText()
            ))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Sucesso", "Caminhão registado com sucesso!")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao guardar: {str(e)}")

    def create_amostras_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Controlo de Amostras (Provetes)"))
        
        form = QFormLayout()
        self.a_data = QDateEdit(QDate.currentDate())
        self.a_volume = QLineEdit()
        self.a_vol_total_hoje = QLabel("Volume Total Hoje: 0 m³")
        
        form.addRow("Data Moldagem:", self.a_data)
        form.addRow("Volume Associado (m³):", self.a_volume)
        
        add_btn = QPushButton("Gerar Amostra")
        add_btn.clicked.connect(self.generate_amostra)
        layout.addLayout(form)
        layout.addWidget(add_btn)
        
        self.amostras_table = QTableWidget(0, 5)
        self.amostras_table.setHorizontalHeaderLabels(["ID", "Data", "Volume", "Ensaio 7d", "Ensaio 28d"])
        layout.addWidget(self.amostras_table)
        
        self.update_amostras_table()
        return page

    def generate_amostra(self):
        try:
            vol = float(self.a_volume.text() or 0)
            data_mold = self.a_data.date().toPython()
            
            # 50m3 Rule: Check total volume today
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT SUM(volume_associado) FROM amostras WHERE data_moldagem = ?", (data_mold.isoformat(),))
            total_vol = cursor.fetchone()[0] or 0
            
            # Automatic dates
            d7 = (data_mold + timedelta(days=7)).isoformat()
            d28 = (data_mold + timedelta(days=28)).isoformat()
            
            # Generate sequential ID A001, A002...
            cursor.execute("SELECT COUNT(*) FROM amostras")
            count = cursor.fetchone()[0] + 1
            num_amostra = f"A{count:03d}"
            
            cursor.execute("""
                INSERT INTO amostras (numero_amostra, data_moldagem, volume_associado, qtd_cubos, data_ensaio_7d, data_ensaio_28d)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (num_amostra, data_mold.isoformat(), vol, 6, d7, d28))
            
            conn.commit()
            conn.close()
            self.update_amostras_table()
            
            msg = f"Amostra {num_amostra} gerada com 6 cubos.\nVolume total hoje: {total_vol + vol} m³"
            if (total_vol + vol) >= 50:
                msg += "\nATENÇÃO: Limite de 50 m³ atingido/ultrapassado!"
                
            QMessageBox.information(self, "Sucesso", msg)
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao gerar amostra: {str(e)}")

    def update_amostras_table(self):
        conn = get_connection()
        df = pd.read_sql_query("SELECT numero_amostra, data_moldagem, volume_associado, data_ensaio_7d, data_ensaio_28d FROM amostras ORDER BY id DESC", conn)
        conn.close()
        
        self.amostras_table.setRowCount(len(df))
        for i, row in df.iterrows():
            for j, val in enumerate(row):
                self.amostras_table.setItem(i, j, QTableWidgetItem(str(val)))

    def create_tanque_page(self):
        page = QWidget()
        layout = QFormLayout(page)
        layout.addRow(QLabel("Registo de Temperatura do Tanque"))
        
        self.t_temp = QLineEdit()
        self.t_obs = QTextEdit()
        
        layout.addRow("Temp. Água (°C):", self.t_temp)
        layout.addRow("Observações:", self.t_obs)
        
        save_btn = QPushButton("Guardar")
        save_btn.clicked.connect(self.save_tanque)
        layout.addRow(save_btn)
        return page

    def save_tanque(self):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO tanque (data, temp_agua, observacoes) VALUES (?, ?, ?)",
                         (QDate.currentDate().toString("yyyy-MM-dd"), float(self.t_temp.text()), self.t_obs.toPlainText()))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Sucesso", "Dados do tanque guardados.")
        except: QMessageBox.critical(self, "Erro", "Verifique os dados.")

    def create_planeamento_page(self):
        page = QWidget()
        layout = QFormLayout(page)
        layout.addRow(QLabel("Planeamento Semanal"))
        
        self.p_data = QDateEdit(QDate.currentDate())
        self.p_tipo = QLineEdit()
        self.p_vol = QLineEdit()
        self.p_local = QLineEdit()
        self.p_obs = QTextEdit()
        
        layout.addRow("Data Semana:", self.p_data)
        layout.addRow("Tipo Betão:", self.p_tipo)
        layout.addRow("Volume Previsto (m³):", self.p_vol)
        layout.addRow("Local:", self.p_local)
        layout.addRow("Obs:", self.p_obs)
        
        btn = QPushButton("Guardar Planeamento")
        btn.clicked.connect(self.save_planeamento)
        layout.addRow(btn)
        return page

    def save_planeamento(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO planeamento (data_semana, tipo_betao, volume_previsto, local_obra, observacoes) VALUES (?,?,?,?,?)",
                     (self.p_data.date().toString("yyyy-MM-dd"), self.p_tipo.text(), self.p_vol.text(), self.p_local.text(), self.p_obs.toPlainText()))
        conn.commit()
        conn.close()
        QMessageBox.information(self, "Sucesso", "Planeamento guardado.")

    def create_ponto_page(self):
        page = QWidget()
        layout = QFormLayout(page)
        layout.addRow(QLabel("Registo de Ponto Diário"))
        
        self.po_in = QTimeEdit(QTime(8, 0))
        self.po_alm_i = QTimeEdit(QTime(12, 0))
        self.po_alm_f = QTimeEdit(QTime(13, 0))
        self.po_out = QTimeEdit(QTime(17, 0))
        self.po_loc = QLineEdit()
        
        layout.addRow("Entrada:", self.po_in)
        layout.addRow("Início Almoço:", self.po_alm_i)
        layout.addRow("Fim Almoço:", self.po_alm_f)
        layout.addRow("Saída:", self.po_out)
        layout.addRow("Localização:", self.po_loc)
        
        btn = QPushButton("Registar Ponto")
        btn.clicked.connect(self.save_ponto)
        layout.addRow(btn)
        return page

    def save_ponto(self):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO ponto (hora_entrada, inicio_almoco, fim_almoco, hora_saida, localizacao) VALUES (?,?,?,?,?)",
                     (self.po_in.time().toString("HH:mm"), self.po_alm_i.time().toString("HH:mm"), 
                      self.po_alm_f.time().toString("HH:mm"), self.po_out.time().toString("HH:mm"), self.po_loc.text()))
        conn.commit()
        conn.close()
        QMessageBox.information(self, "Sucesso", "Ponto registado.")

    def create_fotos_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Registo de Fotos (Armazenamento Local)"))
        
        btn_sel = QPushButton("Selecionar e Guardar Foto")
        btn_sel.clicked.connect(self.add_photo)
        layout.addWidget(btn_sel)
        
        self.photo_desc = QLineEdit()
        self.photo_desc.setPlaceholderText("Descrição da foto...")
        layout.addWidget(self.photo_desc)
        
        return page

    def add_photo(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Selecionar Foto", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            filename = os.path.basename(file_path)
            dest = os.path.join("assets/photos", filename)
            # In a real app, we'd copy the file:
            import shutil
            shutil.copy(file_path, dest)
            
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("INSERT INTO fotos (caminho_arquivo, descricao) VALUES (?, ?)", (dest, self.photo_desc.text()))
            conn.commit()
            conn.close()
            QMessageBox.information(self, "Sucesso", "Foto guardada localmente.")

    def create_exportar_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addWidget(QLabel("Exportação de Dados"))
        
        btn_excel = QPushButton("Exportar Tudo para Excel (.xlsx)")
        btn_excel.clicked.connect(self.export_excel)
        layout.addWidget(btn_excel)
        
        btn_pdf = QPushButton("Gerar Relatório Diário (PDF)")
        btn_pdf.clicked.connect(self.export_pdf)
        layout.addWidget(btn_pdf)
        
        return page

    def export_excel(self):
        try:
            path, _ = QFileDialog.getSaveFileName(self, "Guardar Excel", "Relatorio_Obra.xlsx", "Excel Files (*.xlsx)")
            if path:
                conn = get_connection()
                with pd.ExcelWriter(path) as writer:
                    pd.read_sql_query("SELECT * FROM caminhoes", conn).to_excel(writer, sheet_name='Caminhoes')
                    pd.read_sql_query("SELECT * FROM amostras", conn).to_excel(writer, sheet_name='Amostras')
                    pd.read_sql_query("SELECT * FROM tanque", conn).to_excel(writer, sheet_name='Tanque')
                    pd.read_sql_query("SELECT * FROM ponto", conn).to_excel(writer, sheet_name='Ponto')
                conn.close()
                QMessageBox.information(self, "Sucesso", f"Dados exportados para {path}")
        except Exception as e:
            QMessageBox.critical(self, "Erro", str(e))

    def export_pdf(self):
        try:
            path, _ = QFileDialog.getSaveFileName(self, "Guardar PDF", "Relatorio_Diario.pdf", "PDF Files (*.pdf)")
            if path:
                conn = get_connection()
                df_cam = pd.read_sql_query("SELECT * FROM caminhoes WHERE data_registo = CURRENT_DATE", conn)
                conn.close()

                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Helvetica", 'B', 16)
                pdf.cell(200, 10, txt="Relatório Diário de Obra - Betão", ln=True, align='C')
                pdf.ln(10)
                
                pdf.set_font("Helvetica", 'B', 12)
                pdf.cell(200, 10, txt=f"Data: {datetime.now().strftime('%d/%m/%Y')}", ln=True)
                pdf.ln(5)
                
                pdf.set_font("Helvetica", 'B', 10)
                pdf.cell(40, 10, "Guia", 1)
                pdf.cell(40, 10, "Placa", 1)
                pdf.cell(30, 10, "Chegada", 1)
                pdf.cell(30, 10, "Slump", 1)
                pdf.cell(50, 10, "Temp (B/A)", 1)
                pdf.ln()
                
                pdf.set_font("Helvetica", '', 9)
                for i, r in df_cam.iterrows():
                    pdf.cell(40, 10, str(r['numero_guia']), 1)
                    pdf.cell(40, 10, str(r['placa_veiculo']), 1)
                    pdf.cell(30, 10, str(r['hora_chegada_obra']), 1)
                    pdf.cell(30, 10, str(r['valor_slump']), 1)
                    pdf.cell(50, 10, f"{r['temp_betao']} / {r['temp_ambiente']}", 1)
                    pdf.ln()
                
                pdf.output(path)
                QMessageBox.information(self, "Sucesso", f"Relatório PDF gerado em: {path}")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro PDF: {str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BetaoApp()
    window.show()
    sys.exit(app.exec())
