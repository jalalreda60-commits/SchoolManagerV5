import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QComboBox, QLineEdit, QHeaderView, QAbstractItemView,
    QFrame, QMessageBox)
from PySide6.QtGui import QColor
from PySide6.QtCore import Qt
from datetime import datetime
from models.database import Payment, Receipt, Student
from themes.style import (MONTHS, TABLE_CSS, PRIMARY, PRIMARY_LIGHT, SUCCESS, SUCCESS_LIGHT,
    WARNING, WARNING_LIGHT, INFO, INFO_LIGHT, BORDER, TEXT_MAIN, TEXT_SUB)

BTN     = f'QPushButton {{ background: {PRIMARY}; color: white; border: none; border-radius: 8px; padding: 9px 20px; font-weight: 600; font-size: 13px; }} QPushButton:hover {{ background: #4338CA; }}'
BTN_SEC = 'QPushButton { background: #F3F4F6; color: #374151; border: 1px solid #E5E7EB; border-radius: 8px; padding: 9px 20px; font-weight: 500; font-size: 13px; } QPushButton:hover { background: #E5E7EB; }'


def _mini_card(label, value, accent, light):
    card = QFrame()
    card.setStyleSheet(f'QFrame {{ background: {light}; border: 1px solid {accent}33; border-radius: 12px; border-left: 4px solid {accent}; }}')
    card.setFixedHeight(78)
    cl = QVBoxLayout(card); cl.setContentsMargins(16, 12, 16, 10); cl.setSpacing(3)
    val = QLabel(value); val.setStyleSheet(f'color: {accent}; font-size: 20px; font-weight: 800; background: transparent;')
    lbl = QLabel(label); lbl.setStyleSheet(f'color: {TEXT_SUB}; font-size: 11px; font-weight: 500; background: transparent;')
    cl.addWidget(val); cl.addWidget(lbl)
    card._val = val
    return card


class PaymentsHistoryWidget(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.setStyleSheet('background: transparent;')
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        # Toolbar
        tb = QHBoxLayout(); tb.setSpacing(10)
        self.search = QLineEdit()
        self.search.setPlaceholderText('🔍  Rechercher élève ou N° reçu...')
        self.search.setFixedHeight(40); self.search.setFixedWidth(300)
        self.search.setStyleSheet(f'QLineEdit {{ background: white; border: 1.5px solid {BORDER}; border-radius: 10px; color: {TEXT_MAIN}; padding: 0 14px; font-size: 13px; }} QLineEdit:focus {{ border-color: {PRIMARY}; }}')
        self.search.textChanged.connect(self._filter)

        combo_css = f'QComboBox {{ background: white; border: 1.5px solid {BORDER}; border-radius: 10px; color: {TEXT_MAIN}; padding: 0 12px; font-size: 13px; min-width: 140px; }} QComboBox QAbstractItemView {{ background: white; border: 1px solid {BORDER}; color: {TEXT_MAIN}; selection-background-color: {PRIMARY_LIGHT}; }}'

        self.type_filter = QComboBox(); self.type_filter.setFixedHeight(40)
        self.type_filter.addItem('Tous types')
        self.type_filter.addItem('📅 Mensualité', 'monthly')
        self.type_filter.addItem('🛡️ Assurance', 'insurance')
        self.type_filter.addItem('🚌 Transport', 'transport')
        self.type_filter.setStyleSheet(combo_css)
        self.type_filter.currentIndexChanged.connect(self._filter)

        self.month_filter = QComboBox(); self.month_filter.setFixedHeight(40)
        self.month_filter.addItem('Tous les mois'); self.month_filter.addItems(MONTHS)
        self.month_filter.setStyleSheet(combo_css)
        self.month_filter.currentTextChanged.connect(self._filter)

        open_btn = QPushButton('🧾  Ouvrir Reçu PDF')
        open_btn.setFixedHeight(40); open_btn.setStyleSheet(BTN_SEC)
        open_btn.clicked.connect(self._open_receipt)

        tb.addWidget(self.search); tb.addWidget(self.type_filter); tb.addWidget(self.month_filter)
        tb.addStretch(); tb.addWidget(open_btn)
        layout.addLayout(tb)

        # Summary cards
        cr = QHBoxLayout(); cr.setSpacing(12)
        self.c_total   = _mini_card('Total encaissé',      '0 MAD', SUCCESS, SUCCESS_LIGHT)
        self.c_monthly = _mini_card('Mensualités',         '0 MAD', PRIMARY, PRIMARY_LIGHT)
        self.c_ins     = _mini_card('Assurances',          '0 MAD', INFO,    INFO_LIGHT)
        self.c_trans   = _mini_card('Transport',           '0 MAD', '#0369A1', '#DBEAFE')
        for c in [self.c_total, self.c_monthly, self.c_ins, self.c_trans]:
            cr.addWidget(c)
        layout.addLayout(cr)

        # Table card
        tcard = QFrame()
        tcard.setStyleSheet(f'QFrame {{ background: white; border: 1px solid {BORDER}; border-radius: 14px; }}')
        tcl = QVBoxLayout(tcard); tcl.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels(['N° Reçu', 'Élève', 'Classe', 'Type', 'Période', 'Montant', 'Date', 'Statut'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setStyleSheet(TABLE_CSS)
        tcl.addWidget(self.table)
        layout.addWidget(tcard, 1)

        self.status_lbl = QLabel()
        self.status_lbl.setStyleSheet(f'color: #9CA3AF; font-size: 12px; background: transparent;')
        layout.addWidget(self.status_lbl)

        self.all_payments = []

    def _load_data(self):
        self.all_payments = self.session.query(Payment).order_by(Payment.payment_date.desc()).limit(500).all()
        self._populate_table(self.all_payments)

    def _populate_table(self, payments):
        type_map = {'monthly': '📅 Mensualité', 'insurance': '🛡️ Assurance', 'transport': '🚌 Transport'}
        type_colors = {'monthly': PRIMARY, 'insurance': INFO, 'transport': '#0369A1'}
        self.table.setRowCount(len(payments))
        total = monthly_t = ins_t = trans_t = 0

        for row, p in enumerate(payments):
            student = self.session.query(Student).filter_by(id=p.student_id).first()
            name = f'{student.first_name} {student.last_name}' if student else '—'
            cls  = student.class_name if student else '—'

            rec_item = QTableWidgetItem(p.receipt_number or '—')
            self.table.setItem(row, 0, rec_item)
            self.table.setItem(row, 1, QTableWidgetItem(name))
            self.table.setItem(row, 2, QTableWidgetItem(cls))

            type_item = QTableWidgetItem(type_map.get(p.payment_type, p.payment_type or ''))
            color = type_colors.get(p.payment_type, TEXT_SUB)
            type_item.setForeground(QColor(color))
            self.table.setItem(row, 3, type_item)

            self.table.setItem(row, 4, QTableWidgetItem(f'{p.month or ""} {p.year or ""}'))

            amt_item = QTableWidgetItem(f'{p.amount:.2f} MAD')
            amt_item.setForeground(QColor(SUCCESS))
            self.table.setItem(row, 5, amt_item)

            self.table.setItem(row, 6, QTableWidgetItem(
                p.payment_date.strftime('%d/%m/%Y  %H:%M') if p.payment_date else ''))

            status = QTableWidgetItem('✅  Payé')
            status.setForeground(QColor(SUCCESS))
            self.table.setItem(row, 7, status)
            self.table.setRowHeight(row, 44)

            a = p.amount or 0
            total += a
            if p.payment_type == 'monthly':   monthly_t += a
            elif p.payment_type == 'insurance': ins_t   += a
            elif p.payment_type == 'transport': trans_t += a

        self.c_total._val.setText(f'{total:,.0f} MAD')
        self.c_monthly._val.setText(f'{monthly_t:,.0f} MAD')
        self.c_ins._val.setText(f'{ins_t:,.0f} MAD')
        self.c_trans._val.setText(f'{trans_t:,.0f} MAD')
        self.status_lbl.setText(f'{len(payments)} paiements affichés  •  Total: {total:,.2f} MAD')

    def _filter(self):
        search     = self.search.text().lower()
        type_data  = self.type_filter.currentData()
        month      = self.month_filter.currentText()
        filtered = []
        for p in self.all_payments:
            student = self.session.query(Student).filter_by(id=p.student_id).first()
            name = f'{(student.first_name or "")} {(student.last_name or "")}'.lower() if student else ''
            rec  = (p.receipt_number or '').lower()
            if search and search not in name and search not in rec: continue
            if type_data and p.payment_type != type_data: continue
            if month != 'Tous les mois' and p.month != month: continue
            filtered.append(p)
        self._populate_table(filtered)

    def _open_receipt(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, 'Sélection', 'Veuillez sélectionner un paiement.')
            return
        rec_num = self.table.item(row, 0).text()
        receipt = self.session.query(Receipt).filter_by(receipt_number=rec_num).first()
        if receipt and receipt.pdf_path and os.path.exists(receipt.pdf_path):
            import subprocess, platform
            if platform.system() == 'Linux':   subprocess.Popen(['xdg-open', receipt.pdf_path])
            elif platform.system() == 'Darwin': subprocess.Popen(['open', receipt.pdf_path])
            else: os.startfile(receipt.pdf_path)
        else:
            QMessageBox.warning(self, 'Introuvable', 'Le fichier PDF du reçu est introuvable.')
