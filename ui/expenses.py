import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, QLineEdit, QComboBox,
    QDateEdit, QTextEdit, QMessageBox, QDoubleSpinBox, QHeaderView, QAbstractItemView, QFrame)
from PySide6.QtCore import Qt, QDate
from datetime import datetime, date
from models.database import Expense
from themes.style import (EXPENSE_CATEGORIES, DIALOG_CSS, TABLE_CSS, PRIMARY, PRIMARY_LIGHT,
    SUCCESS, SUCCESS_LIGHT, DANGER, DANGER_LIGHT, WARNING, WARNING_LIGHT, INFO, INFO_LIGHT,
    BORDER, BG_CARD, TEXT_MAIN, TEXT_SUB)

BTN     = f'QPushButton {{ background: {PRIMARY}; color: white; border: none; border-radius: 8px; padding: 9px 20px; font-weight: 600; font-size: 13px; }} QPushButton:hover {{ background: #4338CA; }}'
BTN_SEC = 'QPushButton { background: #F3F4F6; color: #374151; border: 1px solid #E5E7EB; border-radius: 8px; padding: 9px 20px; font-weight: 500; font-size: 13px; } QPushButton:hover { background: #E5E7EB; }'
BTN_DANGER = f'QPushButton {{ background: {DANGER_LIGHT}; color: #DC2626; border: 1px solid #FECACA; border-radius: 8px; padding: 9px 20px; font-weight: 600; font-size: 13px; }} QPushButton:hover {{ background: #FECACA; }}'

def flbl(text):
    l = QLabel(text)
    l.setStyleSheet('color: #374151; font-size: 12px; font-weight: 600; background: transparent;')
    return l


class ExpenseDialog(QDialog):
    def __init__(self, parent=None, expense=None):
        super().__init__(parent)
        self.expense = expense
        self.setWindowTitle('Modifier dépense' if expense else 'Nouvelle dépense')
        self.setFixedSize(540, 500)
        self.setStyleSheet(DIALOG_CSS + 'QDialog { background: #F7F8FC; }')
        self._setup_ui()
        if expense: self._populate(expense)

    def _setup_ui(self):
        outer = QVBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)

        # Header
        hdr = QFrame()
        hdr.setStyleSheet('QFrame { background: #EF4444; }')
        hdr.setFixedHeight(58)
        hl = QHBoxLayout(hdr); hl.setContentsMargins(24, 0, 24, 0)
        ht = QLabel('💸  ' + ('Modifier dépense' if self.expense else 'Nouvelle dépense'))
        ht.setStyleSheet('color: white; font-size: 15px; font-weight: 700; background: transparent;')
        hl.addWidget(ht)
        outer.addWidget(hdr)

        content = QWidget(); content.setStyleSheet('background: transparent;')
        cl = QVBoxLayout(content); cl.setContentsMargins(28, 22, 28, 16); cl.setSpacing(14)

        form = QFormLayout(); form.setSpacing(12); form.setLabelAlignment(Qt.AlignRight)
        self.category = QComboBox(); self.category.addItems(EXPENSE_CATEGORIES); self.category.setEditable(True)
        self.exp_type = QComboBox()
        self.exp_type.addItem('🔒  Fixe', 'fixed')
        self.exp_type.addItem('📊  Variable', 'variable')
        self.description = QLineEdit(); self.description.setPlaceholderText('Description de la dépense...')
        self.amount = QDoubleSpinBox(); self.amount.setRange(0, 999999); self.amount.setSuffix(' MAD')
        self.exp_date = QDateEdit(); self.exp_date.setCalendarPopup(True); self.exp_date.setDate(QDate.currentDate())
        self.paid_by = QLineEdit(); self.paid_by.setPlaceholderText('Nom de la personne...')
        self.notes = QTextEdit(); self.notes.setMaximumHeight(64); self.notes.setPlaceholderText('Notes...')

        form.addRow(flbl('Catégorie:'),     self.category)
        form.addRow(flbl('Type:'),          self.exp_type)
        form.addRow(flbl('Description:'),   self.description)
        form.addRow(flbl('Montant:'),       self.amount)
        form.addRow(flbl('Date:'),          self.exp_date)
        form.addRow(flbl('Payé par:'),      self.paid_by)
        form.addRow(flbl('Notes:'),         self.notes)
        cl.addLayout(form)
        cl.addStretch()
        outer.addWidget(content, 1)

        footer = QFrame()
        footer.setStyleSheet(f'QFrame {{ background: white; border-top: 1px solid {BORDER}; }}')
        footer.setFixedHeight(60)
        fl = QHBoxLayout(footer); fl.setContentsMargins(24, 0, 24, 0); fl.setSpacing(10)
        cancel = QPushButton('Annuler'); cancel.setStyleSheet(BTN_SEC); cancel.clicked.connect(self.reject)
        save = QPushButton('💾  Enregistrer'); save.setStyleSheet(BTN); save.clicked.connect(self.accept)
        fl.addStretch(); fl.addWidget(cancel); fl.addWidget(save)
        outer.addWidget(footer)

    def _populate(self, e):
        if e.category: self.category.setCurrentText(e.category)
        idx = self.exp_type.findData(e.expense_type)
        if idx >= 0: self.exp_type.setCurrentIndex(idx)
        self.description.setText(e.description or '')
        self.amount.setValue(e.amount or 0)
        if e.date: self.exp_date.setDate(QDate(e.date.year, e.date.month, e.date.day))
        self.paid_by.setText(e.paid_by or '')
        self.notes.setText(e.notes or '')

    def get_data(self):
        d = self.exp_date.date()
        return {
            'category': self.category.currentText(),
            'expense_type': self.exp_type.currentData(),
            'description': self.description.text().strip(),
            'amount': self.amount.value(),
            'date': date(d.year(), d.month(), d.day()),
            'paid_by': self.paid_by.text().strip(),
            'notes': self.notes.toPlainText(),
        }


def _summary_card(label, value, accent, light):
    card = QFrame()
    card.setStyleSheet(f'''
        QFrame {{
            background: {light};
            border: 1px solid {accent}33;
            border-radius: 12px;
            border-left: 4px solid {accent};
        }}
    ''')
    card.setFixedHeight(80)
    cl = QVBoxLayout(card); cl.setContentsMargins(16, 12, 16, 12); cl.setSpacing(3)
    val = QLabel(value)
    val.setStyleSheet(f'color: {accent}; font-size: 20px; font-weight: 800; background: transparent;')
    lbl = QLabel(label)
    lbl.setStyleSheet(f'color: {TEXT_SUB}; font-size: 11px; font-weight: 500; background: transparent;')
    cl.addWidget(val); cl.addWidget(lbl)
    card._val = val
    return card


class ExpensesWidget(QWidget):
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
        self.search.setPlaceholderText('🔍  Rechercher une dépense...')
        self.search.setFixedHeight(40); self.search.setFixedWidth(280)
        self.search.setStyleSheet(f'QLineEdit {{ background: white; border: 1.5px solid {BORDER}; border-radius: 10px; color: {TEXT_MAIN}; padding: 0 14px; font-size: 13px; }} QLineEdit:focus {{ border-color: {PRIMARY}; }}')
        self.search.textChanged.connect(self._filter)

        self.cat_filter = QComboBox()
        self.cat_filter.addItem('Toutes catégories'); self.cat_filter.addItems(EXPENSE_CATEGORIES)
        self.cat_filter.setFixedHeight(40)
        self.cat_filter.setStyleSheet(f'QComboBox {{ background: white; border: 1.5px solid {BORDER}; border-radius: 10px; color: {TEXT_MAIN}; padding: 0 12px; font-size: 13px; min-width: 160px; }} QComboBox QAbstractItemView {{ background: white; border: 1px solid {BORDER}; color: {TEXT_MAIN}; selection-background-color: {PRIMARY_LIGHT}; }}')
        self.cat_filter.currentTextChanged.connect(self._filter)

        self.type_filter = QComboBox()
        self.type_filter.addItem('Tous types')
        self.type_filter.addItem('🔒 Fixes', 'fixed')
        self.type_filter.addItem('📊 Variables', 'variable')
        self.type_filter.setFixedHeight(40)
        self.type_filter.setStyleSheet(self.cat_filter.styleSheet())
        self.type_filter.currentIndexChanged.connect(self._filter)

        add_btn = QPushButton('＋  Ajouter dépense')
        add_btn.setFixedHeight(40); add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.setStyleSheet(BTN); add_btn.clicked.connect(self._add_expense)
        tb.addWidget(self.search); tb.addWidget(self.cat_filter); tb.addWidget(self.type_filter)
        tb.addStretch(); tb.addWidget(add_btn)
        layout.addLayout(tb)

        # Summary cards row
        self.cards_row = QHBoxLayout(); self.cards_row.setSpacing(12)
        self.c_total  = _summary_card('Total dépenses',        '0 MAD', DANGER,  DANGER_LIGHT)
        self.c_fixed  = _summary_card('Dépenses fixes',        '0 MAD', '#B45309', WARNING_LIGHT)
        self.c_var    = _summary_card('Dépenses variables',    '0 MAD', '#6D28D9', '#EDE9FE')
        self.c_month  = _summary_card('Ce mois-ci',            '0 MAD', INFO,    INFO_LIGHT)
        for c in [self.c_total, self.c_fixed, self.c_var, self.c_month]:
            self.cards_row.addWidget(c)
        layout.addLayout(self.cards_row)

        # Table card
        tcard = QFrame()
        tcard.setStyleSheet(f'QFrame {{ background: white; border: 1px solid {BORDER}; border-radius: 14px; }}')
        tcl = QVBoxLayout(tcard); tcl.setContentsMargins(0, 0, 0, 0)
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels(['Catégorie','Type','Description','Montant','Date','Payé par','Notes'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setStyleSheet(TABLE_CSS)
        tcl.addWidget(self.table)
        layout.addWidget(tcard, 1)

        # Action bar
        ab = QHBoxLayout(); ab.setSpacing(8)
        self.status_lbl = QLabel()
        self.status_lbl.setStyleSheet('color: #9CA3AF; font-size: 12px; background: transparent;')
        edit_btn = QPushButton('✏️  Modifier'); edit_btn.setStyleSheet(BTN_SEC); edit_btn.clicked.connect(self._edit_expense)
        del_btn  = QPushButton('🗑️  Supprimer'); del_btn.setStyleSheet(BTN_DANGER); del_btn.clicked.connect(self._delete_expense)
        ab.addWidget(self.status_lbl); ab.addStretch(); ab.addWidget(edit_btn); ab.addWidget(del_btn)
        layout.addLayout(ab)

        self.all_expenses = []

    def _load_data(self):
        self.all_expenses = self.session.query(Expense).order_by(Expense.date.desc()).all()
        self._populate_table(self.all_expenses)
        self._update_summary(self.all_expenses)

    def _populate_table(self, expenses):
        type_map = {'fixed': '🔒 Fixe', 'variable': '📊 Variable'}
        self.table.setRowCount(len(expenses))
        for row, e in enumerate(expenses):
            self.table.setItem(row, 0, QTableWidgetItem(e.category or ''))
            self.table.setItem(row, 1, QTableWidgetItem(type_map.get(e.expense_type, e.expense_type or '')))
            self.table.setItem(row, 2, QTableWidgetItem(e.description or ''))
            amt = QTableWidgetItem(f'{e.amount:.2f} MAD')
            amt.setForeground(__import__('PySide6.QtGui', fromlist=['QColor']).QColor(DANGER))
            self.table.setItem(row, 3, amt)
            self.table.setItem(row, 4, QTableWidgetItem(str(e.date) if e.date else ''))
            self.table.setItem(row, 5, QTableWidgetItem(e.paid_by or ''))
            self.table.setItem(row, 6, QTableWidgetItem(e.notes or ''))
            self.table.setRowHeight(row, 44)

    def _update_summary(self, expenses):
        year = datetime.now().year; month = datetime.now().month
        total     = sum(e.amount for e in expenses)
        fixed     = sum(e.amount for e in expenses if e.expense_type == 'fixed')
        variable  = sum(e.amount for e in expenses if e.expense_type == 'variable')
        this_month = sum(e.amount for e in expenses if e.date and e.date.month == month and e.date.year == year)
        self.c_total._val.setText(f'{total:,.0f} MAD')
        self.c_fixed._val.setText(f'{fixed:,.0f} MAD')
        self.c_var._val.setText(f'{variable:,.0f} MAD')
        self.c_month._val.setText(f'{this_month:,.0f} MAD')
        self.status_lbl.setText(f'{len(expenses)} dépenses  •  Total: {total:,.2f} MAD')

    def _filter(self):
        search    = self.search.text().lower()
        cat       = self.cat_filter.currentText()
        type_data = self.type_filter.currentData()
        filtered  = [e for e in self.all_expenses
                     if (not search or search in (e.description or '').lower() or search in (e.category or '').lower())
                     and (cat == 'Toutes catégories' or e.category == cat)
                     and (not type_data or e.expense_type == type_data)]
        self._populate_table(filtered)
        self._update_summary(filtered)

    def _get_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, 'Sélection', 'Veuillez sélectionner une dépense.')
            return None
        return self.all_expenses[row] if row < len(self.all_expenses) else None

    def _add_expense(self):
        dlg = ExpenseDialog(self)
        if dlg.exec():
            self.session.add(Expense(**dlg.get_data())); self.session.commit(); self._load_data()

    def _edit_expense(self):
        e = self._get_selected()
        if not e: return
        dlg = ExpenseDialog(self, e)
        if dlg.exec():
            for k, v in dlg.get_data().items(): setattr(e, k, v)
            self.session.commit(); self._load_data()

    def _delete_expense(self):
        e = self._get_selected()
        if not e: return
        if QMessageBox.question(self, 'Confirmation',
            f'Supprimer cette dépense de {e.amount:.2f} MAD ?',
            QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            self.session.delete(e); self.session.commit(); self._load_data()
