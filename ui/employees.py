import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, QLineEdit, QComboBox,
    QDateEdit, QTextEdit, QMessageBox, QDoubleSpinBox, QHeaderView, QAbstractItemView,
    QTabWidget, QScrollArea, QFrame)
from PySide6.QtCore import Qt, QDate
from datetime import datetime, date
from models.database import Employee, Salary
from themes.style import (DIALOG_CSS, TABLE_CSS, PRIMARY, PRIMARY_LIGHT, SUCCESS,
    SUCCESS_LIGHT, DANGER, DANGER_LIGHT, WARNING, WARNING_LIGHT, BORDER, BG_CARD,
    TEXT_MAIN, TEXT_SUB)

BTN = f'QPushButton {{ background: {PRIMARY}; color: white; border: none; border-radius: 8px; padding: 9px 20px; font-weight: 600; font-size: 13px; }} QPushButton:hover {{ background: #4338CA; }}'
BTN_SEC = 'QPushButton { background: #F3F4F6; color: #374151; border: 1px solid #E5E7EB; border-radius: 8px; padding: 9px 20px; font-weight: 500; font-size: 13px; } QPushButton:hover { background: #E5E7EB; }'
BTN_DANGER = f'QPushButton {{ background: {DANGER_LIGHT}; color: #DC2626; border: 1px solid #FECACA; border-radius: 8px; padding: 9px 20px; font-weight: 600; font-size: 13px; }} QPushButton:hover {{ background: #FECACA; }}'
BTN_SUCCESS = f'QPushButton {{ background: {SUCCESS_LIGHT}; color: #059669; border: 1px solid #A7F3D0; border-radius: 8px; padding: 9px 20px; font-weight: 600; font-size: 13px; }} QPushButton:hover {{ background: #A7F3D0; }}'

TAB_CSS = f"""
    QTabWidget::pane {{ border: none; background: transparent; }}
    QTabBar::tab {{ background: transparent; color: {TEXT_SUB}; border: none;
        border-bottom: 2px solid transparent; padding: 10px 24px;
        font-size: 13px; font-weight: 500; margin-right: 4px; }}
    QTabBar::tab:selected {{ color: {PRIMARY}; border-bottom: 2px solid {PRIMARY}; font-weight: 700; }}
    QTabBar::tab:hover:!selected {{ color: {TEXT_MAIN}; background: #F9FAFB; border-radius: 8px 8px 0 0; }}
"""

def form_label(text):
    l = QLabel(text)
    l.setStyleSheet(f'color: #374151; font-size: 12px; font-weight: 600; background: transparent;')
    return l

def section_header(icon, title, color=None):
    color = color or PRIMARY
    frame = QFrame()
    frame.setStyleSheet(f'QFrame {{ background: {color}; border-radius: 0; }}')
    frame.setFixedHeight(58)
    hl = QHBoxLayout(frame); hl.setContentsMargins(24, 0, 24, 0)
    lbl = QLabel(f'{icon}  {title}')
    lbl.setStyleSheet('color: white; font-size: 15px; font-weight: 700; background: transparent;')
    hl.addWidget(lbl)
    return frame


class EmployeeDialog(QDialog):
    def __init__(self, parent=None, employee=None):
        super().__init__(parent)
        self.employee = employee
        self.setWindowTitle('Modifier employé' if employee else 'Nouvel employé')
        self.setMinimumSize(580, 540)
        self.setStyleSheet(DIALOG_CSS + 'QDialog { background: #F7F8FC; }')
        self._setup_ui()
        if employee: self._populate(employee)

    def _setup_ui(self):
        outer = QVBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)
        outer.addWidget(section_header('👤', 'Modifier employé' if self.employee else 'Ajouter un employé'))

        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setStyleSheet('QScrollArea { border: none; background: transparent; }')
        content = QWidget(); content.setStyleSheet('background: transparent;')
        form = QFormLayout(content); form.setContentsMargins(28, 24, 28, 16); form.setSpacing(14)
        form.setLabelAlignment(Qt.AlignRight)

        self.first_name = QLineEdit(); self.first_name.setPlaceholderText('Prénom')
        self.last_name  = QLineEdit(); self.last_name.setPlaceholderText('Nom')
        self.role = QComboBox()
        role_items = [('👨‍🏫 Enseignant', 'teacher'), ('👔 Personnel', 'staff'),
                      ('🚌 Chauffeur', 'driver'), ('⚙️ Admin', 'admin'), ('🔧 Maintenance', 'maintenance')]
        for display, val in role_items: self.role.addItem(display, val)
        self.phone = QLineEdit(); self.phone.setPlaceholderText('0600000000')
        self.email = QLineEdit(); self.email.setPlaceholderText('email@example.com')
        self.address = QTextEdit(); self.address.setMaximumHeight(64)
        self.hire_date = QDateEdit(); self.hire_date.setCalendarPopup(True)
        self.hire_date.setDate(QDate.currentDate())
        self.base_salary = QDoubleSpinBox()
        self.base_salary.setRange(0, 99999); self.base_salary.setSuffix(' MAD')

        form.addRow(form_label('Prénom *:'), self.first_name)
        form.addRow(form_label('Nom *:'), self.last_name)
        form.addRow(form_label('Poste:'), self.role)
        form.addRow(form_label('Téléphone:'), self.phone)
        form.addRow(form_label('Email:'), self.email)
        form.addRow(form_label('Adresse:'), self.address)
        form.addRow(form_label('Date embauche:'), self.hire_date)
        form.addRow(form_label('Salaire de base:'), self.base_salary)

        scroll.setWidget(content)
        outer.addWidget(scroll, 1)

        footer = QFrame()
        footer.setStyleSheet(f'QFrame {{ background: white; border-top: 1px solid {BORDER}; }}')
        footer.setFixedHeight(60)
        fl = QHBoxLayout(footer); fl.setContentsMargins(24, 0, 24, 0); fl.setSpacing(10)
        cancel = QPushButton('Annuler'); cancel.setStyleSheet(BTN_SEC); cancel.clicked.connect(self.reject)
        save = QPushButton('💾  Enregistrer'); save.setStyleSheet(BTN); save.clicked.connect(self._save)
        fl.addStretch(); fl.addWidget(cancel); fl.addWidget(save)
        outer.addWidget(footer)

    def _populate(self, e):
        self.first_name.setText(e.first_name or ''); self.last_name.setText(e.last_name or '')
        idx = self.role.findData(e.role)
        if idx >= 0: self.role.setCurrentIndex(idx)
        self.phone.setText(e.phone or ''); self.email.setText(e.email or '')
        self.address.setText(e.address or '')
        if e.hire_date: self.hire_date.setDate(QDate(e.hire_date.year, e.hire_date.month, e.hire_date.day))
        self.base_salary.setValue(e.base_salary or 0)

    def _save(self):
        if not self.first_name.text().strip() or not self.last_name.text().strip():
            QMessageBox.warning(self, 'Erreur', 'Prénom et nom sont obligatoires.'); return
        self.accept()

    def get_data(self):
        hd = self.hire_date.date()
        return {
            'first_name': self.first_name.text().strip(),
            'last_name': self.last_name.text().strip(),
            'role': self.role.currentData(),
            'phone': self.phone.text().strip(),
            'email': self.email.text().strip(),
            'address': self.address.toPlainText(),
            'hire_date': date(hd.year(), hd.month(), hd.day()),
            'base_salary': self.base_salary.value(),
        }


class SalaryDialog(QDialog):
    def __init__(self, parent, employee, session):
        super().__init__(parent)
        self.employee = employee; self.session = session
        self.setWindowTitle(f'Salaire — {employee.first_name} {employee.last_name}')
        self.setFixedSize(500, 440)
        self.setStyleSheet(DIALOG_CSS + 'QDialog { background: #F7F8FC; }')
        self._setup_ui()

    def _setup_ui(self):
        outer = QVBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0); outer.setSpacing(0)
        outer.addWidget(section_header('💰', f'Payer salaire — {self.employee.first_name} {self.employee.last_name}', '#10B981'))

        content = QWidget(); content.setStyleSheet('background: transparent;')
        cl = QVBoxLayout(content); cl.setContentsMargins(28, 22, 28, 16); cl.setSpacing(14)

        from themes.style import MONTHS
        form = QFormLayout(); form.setSpacing(12); form.setLabelAlignment(Qt.AlignRight)
        self.month_combo = QComboBox(); self.month_combo.addItems(MONTHS)
        self.year_input = QLineEdit(str(datetime.now().year))
        self.base_amt = QDoubleSpinBox()
        self.base_amt.setRange(0, 99999); self.base_amt.setSuffix(' MAD')
        self.base_amt.setValue(self.employee.base_salary or 0)
        self.bonus = QDoubleSpinBox()
        self.bonus.setRange(0, 99999); self.bonus.setSuffix(' MAD')
        self.notes = QLineEdit(); self.notes.setPlaceholderText('Note optionnelle...')

        self.base_amt.valueChanged.connect(self._update_total)
        self.bonus.valueChanged.connect(self._update_total)

        form.addRow(form_label('Mois:'), self.month_combo)
        form.addRow(form_label('Année:'), self.year_input)
        form.addRow(form_label('Salaire de base:'), self.base_amt)
        form.addRow(form_label('Prime / Bonus:'), self.bonus)
        form.addRow(form_label('Notes:'), self.notes)
        cl.addLayout(form)

        # Total display
        self.total_card = QFrame()
        self.total_card.setStyleSheet(f'QFrame {{ background: {SUCCESS_LIGHT}; border-radius: 12px; border: 1px solid #A7F3D0; }}')
        tcl = QVBoxLayout(self.total_card); tcl.setContentsMargins(20, 14, 20, 14)
        total_title = QLabel('TOTAL À VERSER'); total_title.setStyleSheet(f'color: #065F46; font-size: 11px; font-weight: 700; letter-spacing: 1px; background: transparent;')
        self.total_lbl = QLabel(f'{self.employee.base_salary or 0:.2f} MAD')
        self.total_lbl.setStyleSheet('color: #059669; font-size: 28px; font-weight: 800; background: transparent;')
        tcl.addWidget(total_title); tcl.addWidget(self.total_lbl)
        cl.addWidget(self.total_card)
        cl.addStretch()
        outer.addWidget(content, 1)

        footer = QFrame()
        footer.setStyleSheet(f'QFrame {{ background: white; border-top: 1px solid {BORDER}; }}')
        footer.setFixedHeight(60)
        fl = QHBoxLayout(footer); fl.setContentsMargins(24, 0, 24, 0); fl.setSpacing(10)
        cancel = QPushButton('Annuler'); cancel.setStyleSheet(BTN_SEC); cancel.clicked.connect(self.reject)
        pay_btn = QPushButton('✅  Valider le paiement')
        pay_btn.setStyleSheet(f'QPushButton {{ background: #10B981; color: white; border: none; border-radius: 8px; padding: 9px 22px; font-weight: 700; font-size: 13px; }} QPushButton:hover {{ background: #059669; }}')
        pay_btn.clicked.connect(self._save)
        fl.addStretch(); fl.addWidget(cancel); fl.addWidget(pay_btn)
        outer.addWidget(footer)

    def _update_total(self):
        total = self.base_amt.value() + self.bonus.value()
        self.total_lbl.setText(f'{total:.2f} MAD')

    def _save(self):
        total = self.base_amt.value() + self.bonus.value()
        sal = Salary(employee_id=self.employee.id, month=self.month_combo.currentText(),
            year=int(self.year_input.text() or datetime.now().year),
            base_amount=self.base_amt.value(), bonus=self.bonus.value(),
            total=total, paid=True, paid_date=datetime.now(), notes=self.notes.text())
        self.session.add(sal); self.session.commit()
        QMessageBox.information(self, 'Succès ✅', f'Salaire enregistré: {total:.2f} MAD')
        self.accept()


class EmployeesWidget(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.setStyleSheet('background: transparent;')
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        tabs = QTabWidget()
        tabs.setStyleSheet(TAB_CSS)

        # ── Employees tab ────────────────────────────────────────────
        emp_tab = QWidget(); emp_tab.setStyleSheet('background: transparent;')
        el = QVBoxLayout(emp_tab); el.setContentsMargins(0, 16, 0, 0); el.setSpacing(14)

        # Toolbar
        tb = QHBoxLayout(); tb.setSpacing(10)
        self.search_emp = QLineEdit()
        self.search_emp.setPlaceholderText('🔍  Rechercher...')
        self.search_emp.setFixedHeight(40); self.search_emp.setFixedWidth(260)
        self.search_emp.setStyleSheet(f'QLineEdit {{ background: white; border: 1.5px solid {BORDER}; border-radius: 10px; color: {TEXT_MAIN}; padding: 0 14px; font-size: 13px; }} QLineEdit:focus {{ border-color: {PRIMARY}; }}')
        self.search_emp.textChanged.connect(self._filter_employees)

        self.role_filter = QComboBox()
        self.role_filter.addItem('Tous les postes')
        for display, val in [('👨‍🏫 Enseignants','teacher'),('👔 Personnel','staff'),
                              ('🚌 Chauffeurs','driver'),('⚙️ Admin','admin'),('🔧 Maintenance','maintenance')]:
            self.role_filter.addItem(display, val)
        self.role_filter.setFixedHeight(40)
        self.role_filter.setStyleSheet(f'QComboBox {{ background: white; border: 1.5px solid {BORDER}; border-radius: 10px; color: {TEXT_MAIN}; padding: 0 12px; font-size: 13px; min-width: 160px; }} QComboBox QAbstractItemView {{ background: white; border: 1px solid {BORDER}; color: {TEXT_MAIN}; selection-background-color: {PRIMARY_LIGHT}; }}')
        self.role_filter.currentIndexChanged.connect(self._filter_employees)

        add_btn = QPushButton('＋  Ajouter employé')
        add_btn.setFixedHeight(40); add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.setStyleSheet(BTN); add_btn.clicked.connect(self._add_employee)
        tb.addWidget(self.search_emp); tb.addWidget(self.role_filter)
        tb.addStretch(); tb.addWidget(add_btn)
        el.addLayout(tb)

        # Summary chips
        self.emp_chips = QHBoxLayout(); self.emp_chips.setSpacing(8)
        el.addLayout(self.emp_chips)

        # Table card
        tcard = QFrame()
        tcard.setStyleSheet(f'QFrame {{ background: white; border: 1px solid {BORDER}; border-radius: 14px; }}')
        tcl = QVBoxLayout(tcard); tcl.setContentsMargins(0, 0, 0, 0)
        self.emp_table = QTableWidget()
        self.emp_table.setColumnCount(7)
        self.emp_table.setHorizontalHeaderLabels(['Prénom', 'Nom', 'Poste', 'Téléphone', 'Email', 'Embauché le', 'Salaire de base'])
        self.emp_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.emp_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.emp_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.emp_table.setAlternatingRowColors(True)
        self.emp_table.verticalHeader().setVisible(False)
        self.emp_table.setShowGrid(False)
        self.emp_table.setStyleSheet(TABLE_CSS)
        tcl.addWidget(self.emp_table)
        el.addWidget(tcard, 1)

        # Action bar
        ab = QHBoxLayout(); ab.setSpacing(8)
        self.emp_status = QLabel(); self.emp_status.setStyleSheet(f'color: #9CA3AF; font-size: 12px; background: transparent;')
        edit_btn = QPushButton('✏️  Modifier'); edit_btn.setStyleSheet(BTN_SEC); edit_btn.clicked.connect(self._edit_employee)
        del_btn = QPushButton('🗑️  Supprimer'); del_btn.setStyleSheet(BTN_DANGER); del_btn.clicked.connect(self._delete_employee)
        sal_btn = QPushButton('💰  Payer salaire'); sal_btn.setStyleSheet(BTN_SUCCESS); sal_btn.clicked.connect(self._pay_salary)
        ab.addWidget(self.emp_status); ab.addStretch()
        ab.addWidget(edit_btn); ab.addWidget(del_btn); ab.addWidget(sal_btn)
        el.addLayout(ab)

        # ── Salary history tab ───────────────────────────────────────
        sal_tab = QWidget(); sal_tab.setStyleSheet('background: transparent;')
        sl = QVBoxLayout(sal_tab); sl.setContentsMargins(0, 16, 0, 0); sl.setSpacing(14)

        sal_tb = QHBoxLayout()
        sal_lbl = QLabel('Historique des Salaires')
        sal_lbl.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 15px; font-weight: 700; background: transparent;')
        refresh_btn = QPushButton('↺  Actualiser')
        refresh_btn.setFixedHeight(36); refresh_btn.setStyleSheet(BTN_SEC)
        refresh_btn.clicked.connect(self._load_salary_history)
        sal_tb.addWidget(sal_lbl); sal_tb.addStretch(); sal_tb.addWidget(refresh_btn)
        sl.addLayout(sal_tb)

        stcard = QFrame()
        stcard.setStyleSheet(f'QFrame {{ background: white; border: 1px solid {BORDER}; border-radius: 14px; }}')
        stcl = QVBoxLayout(stcard); stcl.setContentsMargins(0, 0, 0, 0)
        self.sal_table = QTableWidget()
        self.sal_table.setColumnCount(7)
        self.sal_table.setHorizontalHeaderLabels(['Employé', 'Poste', 'Mois', 'Année', 'Salaire base', 'Bonus', 'Total'])
        self.sal_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.sal_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.sal_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.sal_table.setAlternatingRowColors(True)
        self.sal_table.verticalHeader().setVisible(False)
        self.sal_table.setShowGrid(False)
        self.sal_table.setStyleSheet(TABLE_CSS)
        stcl.addWidget(self.sal_table)
        sl.addWidget(stcard, 1)

        self.sal_total_lbl = QLabel()
        self.sal_total_lbl.setStyleSheet(f'color: #9CA3AF; font-size: 12px; background: transparent;')
        sl.addWidget(self.sal_total_lbl)

        tabs.addTab(emp_tab,  '👥  Employés & Enseignants')
        tabs.addTab(sal_tab,  '💰  Historique Salaires')
        layout.addWidget(tabs)

    def _load_data(self):
        self.all_employees = self.session.query(Employee).filter_by(active=True).all()
        self._populate_emp_table(self.all_employees)
        self._update_chips()
        self._load_salary_history()

    def _chip(self, text, color, bg):
        c = QLabel(text)
        c.setStyleSheet(f'color: {color}; background: {bg}; border-radius: 10px; padding: 4px 12px; font-size: 11px; font-weight: 600;')
        return c

    def _update_chips(self):
        for i in reversed(range(self.emp_chips.count())):
            w = self.emp_chips.itemAt(i).widget()
            if w: w.setParent(None)
        total = len(self.all_employees)
        teachers = sum(1 for e in self.all_employees if e.role == 'teacher')
        drivers = sum(1 for e in self.all_employees if e.role == 'driver')
        self.emp_chips.addWidget(self._chip(f'  {total} personnes', PRIMARY, PRIMARY_LIGHT))
        self.emp_chips.addWidget(self._chip(f'👨‍🏫 {teachers} enseignants', '#0369A1', '#DBEAFE'))
        self.emp_chips.addWidget(self._chip(f'🚌 {drivers} chauffeurs', '#92400E', WARNING_LIGHT))
        self.emp_chips.addStretch()
        self.emp_status.setText(f'{total} employés actifs')

    def _populate_emp_table(self, employees):
        role_labels = {'teacher':'👨‍🏫 Enseignant','staff':'👔 Personnel','driver':'🚌 Chauffeur',
                       'admin':'⚙️ Admin','maintenance':'🔧 Maintenance'}
        self.emp_table.setRowCount(len(employees))
        for row, e in enumerate(employees):
            self.emp_table.setItem(row, 0, QTableWidgetItem(e.first_name or ''))
            self.emp_table.setItem(row, 1, QTableWidgetItem(e.last_name or ''))
            self.emp_table.setItem(row, 2, QTableWidgetItem(role_labels.get(e.role, e.role or '')))
            self.emp_table.setItem(row, 3, QTableWidgetItem(e.phone or ''))
            self.emp_table.setItem(row, 4, QTableWidgetItem(e.email or ''))
            self.emp_table.setItem(row, 5, QTableWidgetItem(str(e.hire_date) if e.hire_date else ''))
            self.emp_table.setItem(row, 6, QTableWidgetItem(f'{e.base_salary:.0f} MAD'))
            self.emp_table.setRowHeight(row, 44)

    def _filter_employees(self):
        search = self.search_emp.text().lower()
        role_data = self.role_filter.currentData()
        filtered = [e for e in self.all_employees
                    if (not search or search in (e.first_name or '').lower() or search in (e.last_name or '').lower())
                    and (not role_data or e.role == role_data)]
        self._populate_emp_table(filtered)

    def _load_salary_history(self):
        salaries = self.session.query(Salary).order_by(Salary.year.desc(), Salary.id.desc()).limit(200).all()
        self.sal_table.setRowCount(len(salaries))
        total = 0
        role_labels = {'teacher':'👨‍🏫','staff':'👔','driver':'🚌','admin':'⚙️','maintenance':'🔧'}
        for row, s in enumerate(salaries):
            emp = self.session.query(Employee).filter_by(id=s.employee_id).first()
            name = f'{emp.first_name} {emp.last_name}' if emp else '-'
            role = role_labels.get(emp.role, '') + ' ' + (emp.role or '') if emp else '-'
            self.sal_table.setItem(row, 0, QTableWidgetItem(name))
            self.sal_table.setItem(row, 1, QTableWidgetItem(role))
            self.sal_table.setItem(row, 2, QTableWidgetItem(s.month or ''))
            self.sal_table.setItem(row, 3, QTableWidgetItem(str(s.year or '')))
            self.sal_table.setItem(row, 4, QTableWidgetItem(f'{s.base_amount:.0f} MAD'))
            self.sal_table.setItem(row, 5, QTableWidgetItem(f'{s.bonus:.0f} MAD'))
            self.sal_table.setItem(row, 6, QTableWidgetItem(f'{s.total:.0f} MAD'))
            self.sal_table.setRowHeight(row, 44)
            total += s.total or 0
        self.sal_total_lbl.setText(f'Total versé: {total:,.0f} MAD  •  {len(salaries)} entrées')

    def _get_selected_employee(self):
        row = self.emp_table.currentRow()
        if row < 0:
            QMessageBox.information(self, 'Sélection', 'Veuillez sélectionner un employé.')
            return None
        return self.all_employees[row] if row < len(self.all_employees) else None

    def _add_employee(self):
        dlg = EmployeeDialog(self)
        if dlg.exec():
            emp = Employee(**dlg.get_data())
            self.session.add(emp); self.session.commit(); self._load_data()

    def _edit_employee(self):
        e = self._get_selected_employee()
        if not e: return
        dlg = EmployeeDialog(self, e)
        if dlg.exec():
            for k, v in dlg.get_data().items(): setattr(e, k, v)
            self.session.commit(); self._load_data()

    def _delete_employee(self):
        e = self._get_selected_employee()
        if not e: return
        if QMessageBox.question(self, 'Confirmation', f'Supprimer {e.first_name} {e.last_name} ?',
            QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            e.active = False; self.session.commit(); self._load_data()

    def _pay_salary(self):
        e = self._get_selected_employee()
        if not e: return
        SalaryDialog(self, e, self.session).exec()
        self._load_salary_history()
