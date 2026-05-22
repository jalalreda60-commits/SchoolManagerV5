import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QFrame, QMessageBox, QFileDialog, QGridLayout, QScrollArea)
from PySide6.QtCore import Qt
from datetime import datetime
from themes.style import (PRIMARY, PRIMARY_LIGHT, SUCCESS, SUCCESS_LIGHT, DANGER, DANGER_LIGHT,
    WARNING, WARNING_LIGHT, INFO, INFO_LIGHT, PURPLE, PURPLE_LIGHT, TEAL, TEAL_LIGHT,
    PINK, PINK_LIGHT, BORDER, TEXT_MAIN, TEXT_SUB)


def report_card(icon, title, description, accent, light, callback):
    card = QFrame()
    card.setStyleSheet(f'''
        QFrame {{
            background: white;
            border: 1px solid {BORDER};
            border-radius: 14px;
        }}
        QFrame:hover {{
            border-color: {accent};
            background: {light};
        }}
    ''')
    card.setMinimumHeight(110)
    card.setCursor(Qt.PointingHandCursor)

    layout = QVBoxLayout(card); layout.setContentsMargins(20, 16, 20, 16); layout.setSpacing(8)

    top = QHBoxLayout()
    pill = QLabel(icon); pill.setFixedSize(38, 38); pill.setAlignment(Qt.AlignCenter)
    pill.setStyleSheet(f'background: {light}; border-radius: 10px; font-size: 19px;')
    top.addWidget(pill); top.addStretch()

    arrow = QLabel('→')
    arrow.setStyleSheet(f'color: {accent}; font-size: 18px; font-weight: bold; background: transparent;')
    top.addWidget(arrow)
    layout.addLayout(top)

    t = QLabel(title); t.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 13px; font-weight: 700; background: transparent;')
    d = QLabel(description); d.setStyleSheet(f'color: {TEXT_SUB}; font-size: 11px; background: transparent;')
    d.setWordWrap(True)
    layout.addWidget(t); layout.addWidget(d)

    # Make clickable
    card.mousePressEvent = lambda e: callback()
    return card


class ReportsWidget(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.setStyleSheet('background: transparent;')
        self._setup_ui()

    def _setup_ui(self):
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setStyleSheet('QScrollArea { border: none; background: transparent; }')

        container = QWidget(); container.setStyleSheet('background: transparent;')
        layout = QVBoxLayout(container); layout.setContentsMargins(28, 24, 28, 28); layout.setSpacing(24)

        # Header
        hrow = QHBoxLayout()
        page_lbl = QLabel('Rapports & Exports'); page_lbl.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 20px; font-weight: 800; background: transparent;')
        sub_lbl  = QLabel('Générez et exportez vos rapports en PDF ou Excel')
        sub_lbl.setStyleSheet(f'color: {TEXT_SUB}; font-size: 13px; background: transparent;')
        title_col = QVBoxLayout(); title_col.setSpacing(3)
        title_col.addWidget(page_lbl); title_col.addWidget(sub_lbl)
        hrow.addLayout(title_col); hrow.addStretch()

        self.year_combo = QComboBox()
        year = datetime.now().year
        self.year_combo.addItems([str(y) for y in range(year, year-5, -1)])
        self.year_combo.setFixedHeight(40)
        self.year_combo.setStyleSheet(f'QComboBox {{ background: white; border: 1.5px solid {BORDER}; border-radius: 10px; color: {TEXT_MAIN}; padding: 0 14px; font-size: 13px; min-width: 120px; }} QComboBox QAbstractItemView {{ background: white; border: 1px solid {BORDER}; color: {TEXT_MAIN}; }}')
        year_lbl = QLabel('Année :'); year_lbl.setStyleSheet(f'color: {TEXT_SUB}; font-size: 13px; background: transparent;')
        hrow.addWidget(year_lbl); hrow.addWidget(self.year_combo)
        layout.addLayout(hrow)

        # Section: PDF reports
        sec1 = QLabel('📄  Rapports PDF')
        sec1.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 14px; font-weight: 700; background: transparent;')
        layout.addWidget(sec1)

        grid1 = QGridLayout(); grid1.setSpacing(14)
        pdf_reports = [
            ('📋', 'Liste des Élèves',     'Export PDF complet avec toutes les informations', PRIMARY,  PRIMARY_LIGHT,  self._export_students_pdf),
            ('💰', 'Rapport Financier',    'Revenus, dépenses et bénéfice net annuels',       SUCCESS,  SUCCESS_LIGHT,  self._export_financial_pdf),
            ('👥', 'Liste du Personnel',   'Enseignants, staff et informations de contact',   TEAL,     TEAL_LIGHT,     self._export_employees_pdf),
            ('🚌', 'Rapport Transport',    'Abonnés et flotte de bus',                        INFO,     INFO_LIGHT,     self._export_transport_pdf),
        ]
        for idx, args in enumerate(pdf_reports):
            grid1.addWidget(report_card(*args), idx // 2, idx % 2)
        layout.addLayout(grid1)

        # Section: Excel
        sec2 = QLabel('📊  Exports Excel')
        sec2.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 14px; font-weight: 700; background: transparent;')
        layout.addWidget(sec2)

        grid2 = QGridLayout(); grid2.setSpacing(14)
        excel_reports = [
            ('💳', 'Historique Paiements', 'Tous les paiements avec détails et numéros de reçus', PURPLE, PURPLE_LIGHT, self._export_payments_excel),
            ('📈', 'Analytiques Mensuels', 'Répartition des revenus avec graphiques',              WARNING, WARNING_LIGHT, self._export_analytics_excel),
        ]
        for idx, args in enumerate(excel_reports):
            grid2.addWidget(report_card(*args), 0, idx)
        layout.addLayout(grid2)

        # Section: System
        sec3 = QLabel('⚙️  Système')
        sec3.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 14px; font-weight: 700; background: transparent;')
        layout.addWidget(sec3)

        backup_card = report_card('💾', 'Sauvegarde de la Base de Données',
            'Crée une copie de sauvegarde du fichier SQLite',
            '#6D28D9', '#EDE9FE', self._backup_db)
        grid3 = QGridLayout(); grid3.setSpacing(14)
        grid3.addWidget(backup_card, 0, 0)
        grid3.addWidget(QFrame(), 0, 1)  # spacer
        layout.addLayout(grid3)

        # Status
        self.status_lbl = QLabel()
        self.status_lbl.setStyleSheet(f'color: {SUCCESS}; font-size: 12px; font-weight: 500; background: transparent;')
        layout.addWidget(self.status_lbl)
        layout.addStretch()

        scroll.setWidget(container)
        ol = QVBoxLayout(self); ol.setContentsMargins(0,0,0,0); ol.addWidget(scroll)

    def _show_status(self, msg):
        self.status_lbl.setText(f'✅  {msg}')

    def _export_students_pdf(self):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
            from reportlab.lib.units import mm
            from models.database import Student

            path, _ = QFileDialog.getSaveFileName(self, 'Enregistrer', f'eleves_{datetime.now().year}.pdf', 'PDF (*.pdf)')
            if not path: return

            students = self.session.query(Student).filter_by(active=True).order_by(Student.class_name, Student.last_name).all()
            doc = SimpleDocTemplate(path, pagesize=A4, rightMargin=15*mm, leftMargin=15*mm, topMargin=15*mm, bottomMargin=15*mm)
            styles = getSampleStyleSheet()
            story = []
            story.append(Paragraph(f'<b>Le Schéma — Liste des Élèves {datetime.now().year}</b>',
                ParagraphStyle('t', fontSize=16, textColor=colors.HexColor('#4F46E5'), alignment=1, spaceAfter=6)))
            story.append(Paragraph(f'Généré le {datetime.now().strftime("%d/%m/%Y")} | {len(students)} élèves', styles['Normal']))
            story.append(Spacer(1, 8*mm))
            data = [['Code','Nom','Prénom','Classe','Parent','Téléphone','Transport']]
            for s in students:
                data.append([s.code or '', s.last_name or '', s.first_name or '', s.class_name or '',
                              s.parent_name or '', s.parent_phone or '', '✓' if s.transport else ''])
            t = Table(data, repeatRows=1)
            t.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#4F46E5')),('TEXTCOLOR',(0,0),(-1,0),colors.white),
                ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),9),
                ('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#EAEDF3')),
                ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F9FAFB')]),
                ('PADDING',(0,0),(-1,-1),6),
            ]))
            story.append(t); doc.build(story)
            self._show_status(f'Élèves exportés: {path}')
        except Exception as e: QMessageBox.critical(self, 'Erreur', str(e))

    def _export_financial_pdf(self):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
            from reportlab.lib.units import mm
            from models.database import Payment, Expense
            from themes.style import MONTHS

            path, _ = QFileDialog.getSaveFileName(self, 'Enregistrer', f'rapport_financier_{self.year_combo.currentText()}.pdf', 'PDF (*.pdf)')
            if not path: return

            year = int(self.year_combo.currentText())
            payments = self.session.query(Payment).filter(Payment.year == year).all()
            expenses_year = [e for e in self.session.query(Expense).all() if e.date and e.date.year == year]
            total_rev = sum(p.amount for p in payments)
            total_exp = sum(e.amount for e in expenses_year)
            profit    = total_rev - total_exp

            doc = SimpleDocTemplate(path, pagesize=A4, rightMargin=20*mm, leftMargin=20*mm, topMargin=15*mm, bottomMargin=15*mm)
            story = []
            story.append(Paragraph(f'<b>Rapport Financier {year} — Le Schéma</b>',
                ParagraphStyle('t', fontSize=18, textColor=colors.HexColor('#4F46E5'), alignment=1, spaceAfter=6)))
            story.append(Paragraph(f'Généré le {datetime.now().strftime("%d/%m/%Y %H:%M")}',
                ParagraphStyle('s', fontSize=10, textColor=colors.HexColor('#6B7280'), alignment=1)))
            story.append(Spacer(1,8*mm))
            summary = [['Revenus totaux', f'{total_rev:.2f} MAD'],
                       ['Dépenses totales', f'{total_exp:.2f} MAD'],
                       ['Bénéfice net', f'{profit:.2f} MAD']]
            st = Table(summary, colWidths=[100*mm, 60*mm])
            st.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#D1FAE5')),
                ('BACKGROUND',(0,1),(-1,1),colors.HexColor('#FEE2E2')),
                ('BACKGROUND',(0,2),(-1,2),colors.HexColor('#D1FAE5') if profit>=0 else colors.HexColor('#FEE2E2')),
                ('FONTNAME',(0,0),(-1,-1),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),12),
                ('GRID',(0,0),(-1,-1),0.5,colors.HexColor('#EAEDF3')),
                ('PADDING',(0,0),(-1,-1),10),('ALIGN',(1,0),(1,-1),'RIGHT'),
            ]))
            story.append(st); story.append(Spacer(1,8*mm))
            story.append(Paragraph('<b>Revenus par mois</b>',
                ParagraphStyle('sh', fontSize=13, textColor=colors.HexColor('#4F46E5'), spaceAfter=4)))
            month_data = [['Mois','Mensualités','Assurance','Transport','Total']]
            for m in MONTHS:
                mo = sum(p.amount for p in payments if p.month==m and p.payment_type=='monthly')
                ins = sum(p.amount for p in payments if p.month==m and p.payment_type=='insurance')
                tr = sum(p.amount for p in payments if p.month==m and p.payment_type=='transport')
                if mo+ins+tr > 0:
                    month_data.append([m, f'{mo:.0f}', f'{ins:.0f}', f'{tr:.0f}', f'{mo+ins+tr:.0f} MAD'])
            mt = Table(month_data, repeatRows=1)
            mt.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#4F46E5')),('TEXTCOLOR',(0,0),(-1,0),colors.white),
                ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),9),
                ('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#EAEDF3')),
                ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F9FAFB')]),
                ('PADDING',(0,0),(-1,-1),6),
            ]))
            story.append(mt); doc.build(story)
            self._show_status(f'Rapport financier: {path}')
        except Exception as e: QMessageBox.critical(self, 'Erreur', str(e))

    def _export_payments_excel(self):
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from models.database import Payment, Student

            path, _ = QFileDialog.getSaveFileName(self, 'Enregistrer', f'paiements_{self.year_combo.currentText()}.xlsx', 'Excel (*.xlsx)')
            if not path: return

            wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Paiements'
            hfill = PatternFill(start_color='4F46E5', end_color='4F46E5', fill_type='solid')
            hfont = Font(color='FFFFFF', bold=True)
            for col, h in enumerate(['N° Reçu','Élève','Classe','Type','Mois','Année','Montant (MAD)','Date'], 1):
                c = ws.cell(row=1, column=col, value=h)
                c.fill = hfill; c.font = hfont; c.alignment = Alignment(horizontal='center')

            for row, p in enumerate(self.session.query(Payment).order_by(Payment.payment_date.desc()).all(), 2):
                student = self.session.query(Student).filter_by(id=p.student_id).first()
                ws.cell(row=row, column=1, value=p.receipt_number or '')
                ws.cell(row=row, column=2, value=f'{student.first_name} {student.last_name}' if student else '—')
                ws.cell(row=row, column=3, value=student.class_name if student else '—')
                ws.cell(row=row, column=4, value=p.payment_type or '')
                ws.cell(row=row, column=5, value=p.month or '')
                ws.cell(row=row, column=6, value=p.year or '')
                ws.cell(row=row, column=7, value=p.amount or 0)
                ws.cell(row=row, column=8, value=str(p.payment_date)[:19] if p.payment_date else '')
                if row % 2 == 0:
                    for col in range(1,9):
                        ws.cell(row=row,column=col).fill = PatternFill(start_color='F9FAFB',end_color='F9FAFB',fill_type='solid')

            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = min(max(len(str(c.value or '')) for c in col)+3, 30)
            wb.save(path); self._show_status(f'Paiements Excel: {path}')
        except Exception as e: QMessageBox.critical(self, 'Erreur', str(e))

    def _export_employees_pdf(self):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
            from reportlab.lib.units import mm
            from models.database import Employee

            path, _ = QFileDialog.getSaveFileName(self, 'Enregistrer', f'personnel_{datetime.now().year}.pdf', 'PDF (*.pdf)')
            if not path: return

            employees = self.session.query(Employee).filter_by(active=True).order_by(Employee.role).all()
            doc = SimpleDocTemplate(path, pagesize=A4, rightMargin=15*mm, leftMargin=15*mm, topMargin=15*mm, bottomMargin=15*mm)
            story = []
            story.append(Paragraph(f'<b>Le Schéma — Liste du Personnel</b>',
                ParagraphStyle('t', fontSize=16, textColor=colors.HexColor('#4F46E5'), alignment=1, spaceAfter=6)))
            story.append(Paragraph(f'{len(employees)} personnes', getSampleStyleSheet()['Normal']))
            story.append(Spacer(1, 8*mm))
            data = [['Nom','Prénom','Poste','Téléphone','Email','Embauche','Salaire']]
            for e in employees:
                data.append([e.last_name or '', e.first_name or '', e.role or '',
                              e.phone or '', e.email or '', str(e.hire_date) if e.hire_date else '',
                              f'{e.base_salary:.0f} MAD'])
            t = Table(data, repeatRows=1)
            t.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#14B8A6')),('TEXTCOLOR',(0,0),(-1,0),colors.white),
                ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),9),
                ('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#EAEDF3')),
                ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F9FAFB')]),
                ('PADDING',(0,0),(-1,-1),6),
            ]))
            story.append(t); doc.build(story)
            self._show_status(f'Personnel exporté: {path}')
        except Exception as e: QMessageBox.critical(self, 'Erreur', str(e))

    def _export_transport_pdf(self):
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib import colors
            from reportlab.lib.units import mm
            from models.database import Student, Bus

            path, _ = QFileDialog.getSaveFileName(self, 'Enregistrer', f'transport_{datetime.now().year}.pdf', 'PDF (*.pdf)')
            if not path: return

            students = self.session.query(Student).filter_by(active=True, transport=True).all()
            buses    = self.session.query(Bus).filter_by(active=True).all()
            doc = SimpleDocTemplate(path, pagesize=A4, rightMargin=15*mm, leftMargin=15*mm, topMargin=15*mm, bottomMargin=15*mm)
            story = []
            story.append(Paragraph(f'<b>Le Schéma — Rapport Transport</b>',
                ParagraphStyle('t', fontSize=16, textColor=colors.HexColor('#3B82F6'), alignment=1, spaceAfter=6)))
            story.append(Paragraph(f'Abonnés: {len(students)}  |  Bus actifs: {len(buses)}', getSampleStyleSheet()['Normal']))
            story.append(Spacer(1, 8*mm))
            data = [['Code','Élève','Classe','Parent','Téléphone']]
            for s in students:
                data.append([s.code or '', f'{s.first_name} {s.last_name}',
                              s.class_name or '', s.parent_name or '', s.parent_phone or ''])
            t = Table(data, repeatRows=1)
            t.setStyle(TableStyle([
                ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#3B82F6')),('TEXTCOLOR',(0,0),(-1,0),colors.white),
                ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTSIZE',(0,0),(-1,-1),9),
                ('GRID',(0,0),(-1,-1),0.3,colors.HexColor('#EAEDF3')),
                ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F9FAFB')]),
                ('PADDING',(0,0),(-1,-1),6),
            ]))
            story.append(t); doc.build(story)
            self._show_status(f'Transport exporté: {path}')
        except Exception as e: QMessageBox.critical(self, 'Erreur', str(e))

    def _export_analytics_excel(self):
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment
            from openpyxl.chart import BarChart, Reference
            from models.database import Payment
            from themes.style import MONTHS

            path, _ = QFileDialog.getSaveFileName(self, 'Enregistrer', f'analytiques_{self.year_combo.currentText()}.xlsx', 'Excel (*.xlsx)')
            if not path: return

            year = int(self.year_combo.currentText())
            payments = self.session.query(Payment).filter(Payment.year == year).all()

            wb = openpyxl.Workbook(); ws = wb.active; ws.title = f'Analyse {year}'
            hfill = PatternFill(start_color='4F46E5', end_color='4F46E5', fill_type='solid')
            for col, h in enumerate(['Mois','Mensualités','Assurance','Transport','Total'], 1):
                c = ws.cell(row=1, column=col, value=h)
                c.fill = hfill; c.font = Font(color='FFFFFF', bold=True); c.alignment = Alignment(horizontal='center')

            for row, m in enumerate(MONTHS, 2):
                mo  = sum(p.amount for p in payments if p.month==m and p.payment_type=='monthly')
                ins = sum(p.amount for p in payments if p.month==m and p.payment_type=='insurance')
                tr  = sum(p.amount for p in payments if p.month==m and p.payment_type=='transport')
                ws.cell(row=row,column=1,value=m); ws.cell(row=row,column=2,value=mo)
                ws.cell(row=row,column=3,value=ins); ws.cell(row=row,column=4,value=tr)
                ws.cell(row=row,column=5,value=mo+ins+tr)

            chart = BarChart(); chart.title = f'Revenus {year}'; chart.y_axis.title = 'MAD'
            chart.add_data(Reference(ws, min_col=2, max_col=5, min_row=1, max_row=13), titles_from_data=True)
            chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=13))
            ws.add_chart(chart, 'G2')
            wb.save(path); self._show_status(f'Analytics Excel: {path}')
        except Exception as e: QMessageBox.critical(self, 'Erreur', str(e))

    def _backup_db(self):
        import shutil
        BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        db_path  = os.path.join(BASE_DIR, 'database', 'school.db')
        backup_dir = os.path.join(BASE_DIR, 'backups'); os.makedirs(backup_dir, exist_ok=True)
        ts   = datetime.now().strftime('%Y%m%d_%H%M%S')
        dest = os.path.join(backup_dir, f'school_backup_{ts}.db')
        shutil.copy2(db_path, dest)
        self._show_status(f'Sauvegarde créée: {dest}')
        QMessageBox.information(self, 'Sauvegarde réussie ✅', f'Base de données sauvegardée:\n{dest}')
