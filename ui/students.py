import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout, QLineEdit, QComboBox, QCheckBox,
    QDateEdit, QTextEdit, QMessageBox, QFileDialog, QFrame, QScrollArea, QDoubleSpinBox,
    QHeaderView, QAbstractItemView, QSizePolicy)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QPixmap
from datetime import datetime, date

from models.database import get_session, Student
from themes.style import CLASSES, DIALOG_CSS, TABLE_CSS, PRIMARY, PRIMARY_LIGHT, SUCCESS, DANGER, BORDER, BG_CARD

BTN = f'''
    QPushButton {{ background: {PRIMARY}; color: white; border: none; border-radius: 8px;
        padding: 9px 20px; font-weight: 600; font-size: 13px; }}
    QPushButton:hover {{ background: #4338CA; }}
'''
BTN_SEC = '''
    QPushButton { background: #F3F4F6; color: #374151; border: 1px solid #E5E7EB;
        border-radius: 8px; padding: 9px 20px; font-weight: 500; font-size: 13px; }
    QPushButton:hover { background: #E5E7EB; }
'''
BTN_DANGER = '''
    QPushButton { background: #FEE2E2; color: #DC2626; border: 1px solid #FECACA;
        border-radius: 8px; padding: 9px 20px; font-weight: 600; font-size: 13px; }
    QPushButton:hover { background: #FECACA; }
'''
BTN_SUCCESS = '''
    QPushButton { background: #D1FAE5; color: #059669; border: 1px solid #A7F3D0;
        border-radius: 8px; padding: 9px 20px; font-weight: 600; font-size: 13px; }
    QPushButton:hover { background: #A7F3D0; }
'''


class StudentDialog(QDialog):
    def __init__(self, parent=None, student=None):
        super().__init__(parent)
        self.student = student
        self.photo_path = student.photo if student and student.photo else None
        self.setWindowTitle('Modifier élève' if student else 'Nouvel élève')
        self.setMinimumSize(640, 620)
        self.setStyleSheet(DIALOG_CSS + f'QDialog {{ background: #F7F8FC; }}')
        self._setup_ui()
        if student: self._populate(student)

    def _setup_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Header
        header = QFrame()
        header.setStyleSheet(f'QFrame {{ background: {PRIMARY}; border-radius: 0; }}')
        header.setFixedHeight(64)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(24, 0, 24, 0)
        htitle = QLabel('👤  ' + ('Modifier élève' if self.student else 'Ajouter un élève'))
        htitle.setStyleSheet('color: white; font-size: 16px; font-weight: 700; background: transparent;')
        hl.addWidget(htitle)
        outer.addWidget(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet('QScrollArea { border: none; background: #F7F8FC; }')
        content = QWidget(); content.setStyleSheet('background: transparent;')
        form = QFormLayout(content)
        form.setContentsMargins(28, 24, 28, 16)
        form.setSpacing(14)
        form.setLabelAlignment(Qt.AlignRight)

        def lbl(t):
            l = QLabel(t)
            l.setStyleSheet('color: #374151; font-size: 12px; font-weight: 600; background: transparent;')
            return l

        self.first_name = QLineEdit(); self.first_name.setPlaceholderText('Prénom')
        self.last_name = QLineEdit(); self.last_name.setPlaceholderText('Nom de famille')
        self.gender = QComboBox(); self.gender.addItems(['Masculin', 'Féminin'])
        self.birth_date = QDateEdit(); self.birth_date.setCalendarPopup(True)
        self.birth_date.setDate(QDate(2010, 1, 1))
        self.class_name = QComboBox(); self.class_name.addItems(CLASSES)
        self.address = QTextEdit(); self.address.setMaximumHeight(64)
        self.parent_name = QLineEdit(); self.parent_name.setPlaceholderText('Nom du parent/tuteur')
        self.parent_phone = QLineEdit(); self.parent_phone.setPlaceholderText('0600000000')
        self.emergency_phone = QLineEdit(); self.emergency_phone.setPlaceholderText('Téléphone urgence')
        self.monthly_fee = QDoubleSpinBox()
        self.monthly_fee.setRange(0, 99999); self.monthly_fee.setSuffix(' MAD')
        self.transport_cb = QCheckBox('Inscrit au transport scolaire')
        self.insurance_cb = QCheckBox('Assurance annuelle payée')
        self.notes = QTextEdit(); self.notes.setMaximumHeight(64)
        self.notes.setPlaceholderText('Notes additionnelles...')

        photo_row = QHBoxLayout()
        self.photo_preview = QLabel('📷')
        self.photo_preview.setFixedSize(72, 72)
        self.photo_preview.setAlignment(Qt.AlignCenter)
        self.photo_preview.setStyleSheet(f'border: 2px dashed {BORDER}; border-radius: 36px; background: white; font-size: 22px;')
        pick = QPushButton('Choisir photo')
        pick.setStyleSheet(BTN_SEC); pick.clicked.connect(self._pick_photo)
        photo_row.addWidget(self.photo_preview); photo_row.addWidget(pick); photo_row.addStretch()

        form.addRow(lbl('Prénom *:'), self.first_name)
        form.addRow(lbl('Nom *:'), self.last_name)
        form.addRow(lbl('Sexe:'), self.gender)
        form.addRow(lbl('Date de naissance:'), self.birth_date)
        form.addRow(lbl('Classe:'), self.class_name)
        form.addRow(lbl('Adresse:'), self.address)
        form.addRow(lbl('Parent/Tuteur:'), self.parent_name)
        form.addRow(lbl('Tél. parent:'), self.parent_phone)
        form.addRow(lbl('Tél. urgence:'), self.emergency_phone)
        form.addRow(lbl('Frais mensuel:'), self.monthly_fee)
        form.addRow('', self.transport_cb)
        form.addRow('', self.insurance_cb)
        form.addRow(lbl('Notes:'), self.notes)
        form.addRow(lbl('Photo:'), photo_row)

        scroll.setWidget(content)
        outer.addWidget(scroll, 1)

        # Footer
        footer = QFrame()
        footer.setStyleSheet(f'QFrame {{ background: white; border-top: 1px solid {BORDER}; }}')
        footer.setFixedHeight(60)
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(24, 0, 24, 0)
        fl.setSpacing(10)
        cancel = QPushButton('Annuler'); cancel.setStyleSheet(BTN_SEC)
        cancel.clicked.connect(self.reject)
        save = QPushButton('💾  Enregistrer'); save.setStyleSheet(BTN)
        save.clicked.connect(self._save)
        fl.addStretch(); fl.addWidget(cancel); fl.addWidget(save)
        outer.addWidget(footer)

    def _pick_photo(self):
        path, _ = QFileDialog.getOpenFileName(self, 'Choisir une photo', '', 'Images (*.png *.jpg *.jpeg)')
        if path:
            self.photo_path = path
            pix = QPixmap(path).scaled(72, 72, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            self.photo_preview.setPixmap(pix)

    def _populate(self, s):
        self.first_name.setText(s.first_name or '')
        self.last_name.setText(s.last_name or '')
        if s.gender: self.gender.setCurrentText(s.gender)
        if s.birth_date: self.birth_date.setDate(QDate(s.birth_date.year, s.birth_date.month, s.birth_date.day))
        if s.class_name: self.class_name.setCurrentText(s.class_name)
        self.address.setText(s.address or '')
        self.parent_name.setText(s.parent_name or '')
        self.parent_phone.setText(s.parent_phone or '')
        self.emergency_phone.setText(s.emergency_phone or '')
        self.monthly_fee.setValue(s.monthly_fee or 0)
        self.transport_cb.setChecked(s.transport or False)
        self.insurance_cb.setChecked(s.insurance_paid or False)
        self.notes.setText(s.notes or '')
        if s.photo and os.path.exists(s.photo):
            pix = QPixmap(s.photo).scaled(72, 72, Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            self.photo_preview.setPixmap(pix)

    def _save(self):
        if not self.first_name.text().strip() or not self.last_name.text().strip():
            QMessageBox.warning(self, 'Champs manquants', 'Prénom et nom sont obligatoires.')
            return
        self.accept()

    def get_data(self):
        bd = self.birth_date.date()
        return {
            'first_name': self.first_name.text().strip(),
            'last_name': self.last_name.text().strip(),
            'gender': self.gender.currentText(),
            'birth_date': date(bd.year(), bd.month(), bd.day()),
            'class_name': self.class_name.currentText(),
            'address': self.address.toPlainText(),
            'parent_name': self.parent_name.text().strip(),
            'parent_phone': self.parent_phone.text().strip(),
            'emergency_phone': self.emergency_phone.text().strip(),
            'monthly_fee': self.monthly_fee.value(),
            'transport': self.transport_cb.isChecked(),
            'insurance_paid': self.insurance_cb.isChecked(),
            'notes': self.notes.toPlainText(),
            'photo': self.photo_path,
        }


class StudentsWidget(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.setStyleSheet('background: transparent;')
        self._setup_ui()
        self._load_students()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(18)

        # Toolbar
        toolbar = QHBoxLayout(); toolbar.setSpacing(10)
        self.search = QLineEdit()
        self.search.setPlaceholderText('🔍  Rechercher un élève...')
        self.search.setFixedHeight(40)
        self.search.setFixedWidth(300)
        self.search.setStyleSheet(f'''
            QLineEdit {{ background: white; border: 1.5px solid {BORDER}; border-radius: 10px;
                color: #1A1D2E; padding: 0 14px; font-size: 13px; }}
            QLineEdit:focus {{ border-color: #4F46E5; }}
        ''')
        self.search.textChanged.connect(self._filter)

        self.cls_filter = QComboBox()
        self.cls_filter.addItem('Toutes les classes')
        self.cls_filter.addItems(CLASSES)
        self.cls_filter.setFixedHeight(40)
        self.cls_filter.setStyleSheet(f'''
            QComboBox {{ background: white; border: 1.5px solid {BORDER}; border-radius: 10px;
                color: #374151; padding: 0 12px; font-size: 13px; min-width: 160px; }}
            QComboBox:focus {{ border-color: #4F46E5; }}
            QComboBox QAbstractItemView {{ background: white; border: 1px solid {BORDER};
                border-radius: 8px; color: #374151; selection-background-color: #EEF2FF; }}
        ''')
        self.cls_filter.currentTextChanged.connect(self._filter)

        add_btn = QPushButton('＋  Ajouter un élève')
        add_btn.setFixedHeight(40)
        add_btn.setCursor(Qt.PointingHandCursor)
        add_btn.setStyleSheet(BTN)
        add_btn.clicked.connect(self._add_student)

        toolbar.addWidget(self.search)
        toolbar.addWidget(self.cls_filter)
        toolbar.addStretch()
        toolbar.addWidget(add_btn)
        layout.addLayout(toolbar)

        # Stats chips
        self.chips_row = QHBoxLayout(); self.chips_row.setSpacing(8)
        layout.addLayout(self.chips_row)

        # Table card
        table_card = QFrame()
        table_card.setStyleSheet(f'QFrame {{ background: white; border: 1px solid {BORDER}; border-radius: 14px; }}')
        tcl = QVBoxLayout(table_card)
        tcl.setContentsMargins(0, 0, 0, 0)

        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels(['Code','Prénom','Nom','Classe','Parent','Téléphone','Transport','Assurance','Frais/Mois'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setStyleSheet(TABLE_CSS)
        self.table.doubleClicked.connect(self._edit_student)
        tcl.addWidget(self.table)
        layout.addWidget(table_card, 1)

        # Action bar
        action_bar = QHBoxLayout(); action_bar.setSpacing(8)
        self.status_lbl = QLabel()
        self.status_lbl.setStyleSheet('color: #9CA3AF; font-size: 12px; background: transparent;')
        edit_btn = QPushButton('✏️  Modifier')
        edit_btn.setStyleSheet(BTN_SEC); edit_btn.clicked.connect(self._edit_student)
        del_btn = QPushButton('🗑️  Supprimer')
        del_btn.setStyleSheet(BTN_DANGER); del_btn.clicked.connect(self._delete_student)
        pay_btn = QPushButton('💳  Enregistrer paiement')
        pay_btn.setStyleSheet(BTN_SUCCESS); pay_btn.clicked.connect(self._open_payment)
        action_bar.addWidget(self.status_lbl)
        action_bar.addStretch()
        action_bar.addWidget(edit_btn); action_bar.addWidget(del_btn); action_bar.addWidget(pay_btn)
        layout.addLayout(action_bar)

        self.all_students = []

    def _chip(self, text, color, bg):
        c = QLabel(text)
        c.setStyleSheet(f'color: {color}; background: {bg}; border-radius: 10px; padding: 4px 12px; font-size: 11px; font-weight: 600;')
        return c

    def _generate_code(self):
        year = datetime.now().year
        count = self.session.query(Student).count()
        return f'STU-{year}-{count+1:04d}'

    def _load_students(self):
        self.all_students = self.session.query(Student).filter_by(active=True).all()
        self._populate_table(self.all_students)
        # Chips
        for i in reversed(range(self.chips_row.count())):
            w = self.chips_row.itemAt(i).widget()
            if w: w.setParent(None)
        total = len(self.all_students)
        transport = sum(1 for s in self.all_students if s.transport)
        no_ins = sum(1 for s in self.all_students if not s.insurance_paid)
        from themes.style import PRIMARY_LIGHT, SUCCESS_LIGHT, WARNING_LIGHT
        self.chips_row.addWidget(self._chip(f'  {total} élèves au total', PRIMARY, PRIMARY_LIGHT))
        self.chips_row.addWidget(self._chip(f'  {transport} transport', '#0369A1', '#DBEAFE'))
        if no_ins:
            self.chips_row.addWidget(self._chip(f'  ⚠ {no_ins} sans assurance', '#B45309', WARNING_LIGHT))
        self.chips_row.addStretch()
        self.status_lbl.setText(f'{total} élèves  •  Double-clic pour modifier')

    def _populate_table(self, students):
        self.table.setRowCount(len(students))
        for row, s in enumerate(students):
            self.table.setItem(row, 0, QTableWidgetItem(s.code or ''))
            self.table.setItem(row, 1, QTableWidgetItem(s.first_name or ''))
            self.table.setItem(row, 2, QTableWidgetItem(s.last_name or ''))
            self.table.setItem(row, 3, QTableWidgetItem(s.class_name or ''))
            self.table.setItem(row, 4, QTableWidgetItem(s.parent_name or ''))
            self.table.setItem(row, 5, QTableWidgetItem(s.parent_phone or ''))
            self.table.setItem(row, 6, QTableWidgetItem('✅  Oui' if s.transport else '—'))
            self.table.setItem(row, 7, QTableWidgetItem('✅  Oui' if s.insurance_paid else '❌  Non'))
            self.table.setItem(row, 8, QTableWidgetItem(f'{s.monthly_fee:.0f} MAD'))
            self.table.setRowHeight(row, 44)

    def _filter(self):
        search = self.search.text().lower()
        cls = self.cls_filter.currentText()
        filtered = [s for s in self.all_students
                    if (not search or search in (s.first_name or '').lower()
                        or search in (s.last_name or '').lower()
                        or search in (s.code or '').lower()
                        or search in (s.parent_name or '').lower())
                    and (cls == 'Toutes les classes' or s.class_name == cls)]
        self._populate_table(filtered)

    def _get_selected(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, 'Sélection', 'Veuillez sélectionner un élève.')
            return None
        code = self.table.item(row, 0).text()
        return self.session.query(Student).filter_by(code=code).first()

    def _add_student(self):
        dlg = StudentDialog(self)
        if dlg.exec():
            data = dlg.get_data()
            s = Student(**data, code=self._generate_code(), registration_date=date.today())
            self.session.add(s); self.session.commit()
            self._load_students()
            QMessageBox.information(self, 'Succès ✅', f'Élève ajouté — Code: {s.code}')

    def _edit_student(self):
        s = self._get_selected()
        if not s: return
        dlg = StudentDialog(self, s)
        if dlg.exec():
            for k, v in dlg.get_data().items(): setattr(s, k, v)
            self.session.commit(); self._load_students()

    def _delete_student(self):
        s = self._get_selected()
        if not s: return
        if QMessageBox.question(self, 'Confirmation',
            f'Supprimer {s.first_name} {s.last_name} ?',
            QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
            s.active = False; self.session.commit(); self._load_students()

    def _open_payment(self):
        s = self._get_selected()
        if not s: return
        PaymentDialog(self, s, self.session).exec()
        self._load_students()


class PaymentDialog(QDialog):
    def __init__(self, parent, student, session):
        super().__init__(parent)
        self.student = student; self.session = session
        self.setWindowTitle(f'Paiement — {student.first_name} {student.last_name}')
        self.setFixedSize(520, 460)
        self.setStyleSheet(DIALOG_CSS + 'QDialog { background: #F7F8FC; }')
        self._setup_ui()

    def _setup_ui(self):
        outer = QVBoxLayout(self); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)

        # Header
        header = QFrame()
        header.setStyleSheet('QFrame { background: #10B981; }')
        header.setFixedHeight(60)
        hl = QHBoxLayout(header); hl.setContentsMargins(24,0,24,0)
        hl.addWidget(QLabel('💳  Enregistrer un Paiement') if True else None)
        title = QLabel('💳  Enregistrer un Paiement')
        title.setStyleSheet('color: white; font-size: 15px; font-weight: 700; background: transparent;')
        hl.addWidget(title)
        outer.addWidget(header)

        content = QWidget(); content.setStyleSheet('background: transparent;')
        cl = QVBoxLayout(content); cl.setContentsMargins(28,20,28,20); cl.setSpacing(14)

        # Student info chip
        info = QFrame()
        info.setStyleSheet(f'QFrame {{ background: white; border: 1px solid {BORDER}; border-radius: 10px; }}')
        il = QHBoxLayout(info); il.setContentsMargins(14,10,14,10)
        name_lbl = QLabel(f'<b>{self.student.first_name} {self.student.last_name}</b>  ·  {self.student.class_name}  ·  {self.student.code}')
        name_lbl.setStyleSheet('color: #374151; font-size: 12px; background: transparent;')
        il.addWidget(name_lbl)
        cl.addWidget(info)

        form = QFormLayout(); form.setSpacing(12)
        def lbl(t):
            l = QLabel(t); l.setStyleSheet('color: #374151; font-size: 12px; font-weight: 600; background: transparent;')
            return l

        from themes.style import MONTHS
        self.pay_type = QComboBox(); self.pay_type.addItems(['Mensualité', 'Assurance', 'Transport'])
        self.pay_type.currentTextChanged.connect(self._update_amount)
        self.month_combo = QComboBox(); self.month_combo.addItems(MONTHS)
        self.year_input = QLineEdit(str(datetime.now().year))
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(0, 99999); self.amount_input.setSuffix(' MAD')
        self.amount_input.setValue(self.student.monthly_fee or 0)

        form.addRow(lbl('Type de paiement:'), self.pay_type)
        form.addRow(lbl('Mois:'), self.month_combo)
        form.addRow(lbl('Année:'), self.year_input)
        form.addRow(lbl('Montant:'), self.amount_input)

        # Amount preview
        self.preview_lbl = QLabel()
        self.preview_lbl.setAlignment(Qt.AlignCenter)
        self.preview_lbl.setStyleSheet('color: #059669; font-size: 22px; font-weight: 800; background: #D1FAE5; border-radius: 10px; padding: 12px;')
        self._update_amount_preview()
        self.amount_input.valueChanged.connect(self._update_amount_preview)

        cl.addLayout(form)
        cl.addWidget(self.preview_lbl)
        cl.addStretch()
        outer.addWidget(content, 1)

        footer = QFrame()
        footer.setStyleSheet(f'QFrame {{ background: white; border-top: 1px solid {BORDER}; }}')
        footer.setFixedHeight(60)
        fl = QHBoxLayout(footer); fl.setContentsMargins(24,0,24,0); fl.setSpacing(10)
        cancel = QPushButton('Annuler'); cancel.setStyleSheet(BTN_SEC); cancel.clicked.connect(self.reject)
        pay_btn = QPushButton('✅  Valider & Générer Reçu')
        pay_btn.setStyleSheet(f'QPushButton {{ background: #10B981; color: white; border: none; border-radius: 8px; padding: 9px 20px; font-weight: 700; font-size: 13px; }} QPushButton:hover {{ background: #059669; }}')
        pay_btn.clicked.connect(self._save)
        fl.addStretch(); fl.addWidget(cancel); fl.addWidget(pay_btn)
        outer.addWidget(footer)

    def _update_amount_preview(self):
        val = self.amount_input.value() if hasattr(self, 'amount_input') else 0
        self.preview_lbl.setText(f'{val:.2f} MAD')

    def _update_amount(self, pay_type):
        from models.database import get_session, Setting
        s = get_session()
        if pay_type == 'Mensualité':
            self.amount_input.setValue(self.student.monthly_fee or 0)
        elif pay_type == 'Assurance':
            ins = s.query(Setting).filter_by(key='insurance_fee').first()
            self.amount_input.setValue(float(ins.value) if ins else 500)
        else:
            tr = s.query(Setting).filter_by(key='transport_fee').first()
            self.amount_input.setValue(float(tr.value) if tr else 300)
        s.close()
        self._update_amount_preview()

    def _save(self):
        from models.database import Payment, Receipt
        from services.receipt_service import generate_receipt_pdf
        type_map = {'Mensualité': 'monthly', 'Assurance': 'insurance', 'Transport': 'transport'}
        label = self.pay_type.currentText()
        payment = Payment(
            student_id=self.student.id, payment_type=type_map.get(label, 'monthly'),
            amount=self.amount_input.value(), month=self.month_combo.currentText(),
            year=int(self.year_input.text() or datetime.now().year), payment_date=datetime.now())
        self.session.add(payment); self.session.flush()
        try:
            filepath, rec_num = generate_receipt_pdf(self.session, self.student, payment, label)
            payment.receipt_number = rec_num
            self.session.add(Receipt(receipt_number=rec_num, student_id=self.student.id,
                payment_id=payment.id, amount=payment.amount, payment_type=payment.payment_type,
                pdf_path=filepath))
            self.session.commit()
            if QMessageBox.question(self, '✅ Reçu généré',
                f'Paiement enregistré!\nReçu N° {rec_num}\n\nOuvrir le PDF?',
                QMessageBox.Yes | QMessageBox.No) == QMessageBox.Yes:
                import subprocess, platform
                if platform.system() == 'Linux': subprocess.Popen(['xdg-open', filepath])
                elif platform.system() == 'Darwin': subprocess.Popen(['open', filepath])
                else: os.startfile(filepath)
        except Exception as e:
            self.session.commit()
            QMessageBox.information(self, 'Enregistré', f'Paiement enregistré.\nNote PDF: {e}')
        self.accept()
