import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFormLayout, QGroupBox, QMessageBox, QFrame, QDoubleSpinBox, QScrollArea)
from PySide6.QtCore import Qt
from models.database import Setting
from themes.style import PRIMARY, PRIMARY_LIGHT, SUCCESS, SUCCESS_LIGHT, BORDER, TEXT_MAIN, TEXT_SUB

BTN = f'QPushButton {{ background: {PRIMARY}; color: white; border: none; border-radius: 8px; padding: 11px 28px; font-weight: 700; font-size: 14px; }} QPushButton:hover {{ background: #4338CA; }}'
FIELD = f'QLineEdit, QDoubleSpinBox {{ background: white; border: 1.5px solid {BORDER}; border-radius: 8px; color: {TEXT_MAIN}; padding: 9px 13px; font-size: 13px; }} QLineEdit:focus, QDoubleSpinBox:focus {{ border-color: {PRIMARY}; }}'

def section_card(title, icon):
    frame = QFrame()
    frame.setStyleSheet(f'''
        QFrame {{
            background: white;
            border: 1px solid {BORDER};
            border-radius: 14px;
        }}
    ''')
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(24, 20, 24, 20)
    layout.setSpacing(16)

    header = QHBoxLayout()
    icon_lbl = QLabel(icon)
    icon_lbl.setFixedSize(36, 36)
    icon_lbl.setAlignment(Qt.AlignCenter)
    icon_lbl.setStyleSheet(f'background: {PRIMARY_LIGHT}; border-radius: 10px; font-size: 18px;')
    title_lbl = QLabel(title)
    title_lbl.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 14px; font-weight: 700; background: transparent;')
    header.addWidget(icon_lbl)
    header.addWidget(title_lbl)
    header.addStretch()
    layout.addLayout(header)

    divider = QFrame()
    divider.setFrameShape(QFrame.HLine)
    divider.setStyleSheet(f'background: {BORDER}; max-height: 1px; border: none;')
    layout.addWidget(divider)

    return frame, layout


def flbl(t):
    l = QLabel(t)
    l.setStyleSheet(f'color: #374151; font-size: 12px; font-weight: 600; background: transparent; min-width: 160px;')
    return l


class SettingsWidget(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.setStyleSheet('background: transparent;')
        self._setup_ui()
        self._load_settings()

    def _setup_ui(self):
        scroll = QScrollArea(); scroll.setWidgetResizable(True)
        scroll.setStyleSheet('QScrollArea { border: none; background: transparent; }')

        container = QWidget(); container.setStyleSheet('background: transparent;')
        layout = QVBoxLayout(container)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(20)

        page_title = QLabel('Paramètres de l\'application')
        page_title.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 20px; font-weight: 800; background: transparent;')
        page_sub = QLabel('Configurez les informations de votre établissement et les tarifs.')
        page_sub.setStyleSheet(f'color: {TEXT_SUB}; font-size: 13px; background: transparent;')
        layout.addWidget(page_title)
        layout.addWidget(page_sub)

        # ── School info card ─────────────────────────────────────────
        school_card, school_layout = section_card('Informations de l\'École', '🏫')
        form1 = QFormLayout(); form1.setSpacing(12); form1.setLabelAlignment(Qt.AlignRight)
        form1.setStyleSheet(FIELD)

        self.school_name    = QLineEdit(); self.school_name.setStyleSheet(FIELD)
        self.school_address = QLineEdit(); self.school_address.setStyleSheet(FIELD)
        self.school_phone   = QLineEdit(); self.school_phone.setStyleSheet(FIELD)
        self.school_email   = QLineEdit(); self.school_email.setStyleSheet(FIELD)

        for label, widget in [
            ('Nom de l\'école:', self.school_name),
            ('Adresse complète:', self.school_address),
            ('Téléphone:', self.school_phone),
            ('Email contact:', self.school_email),
        ]:
            form1.addRow(flbl(label), widget)
        school_layout.addLayout(form1)
        layout.addWidget(school_card)

        # ── Fees card ────────────────────────────────────────────────
        fees_card, fees_layout = section_card('Tarifs par Défaut', '💰')
        form2 = QFormLayout(); form2.setSpacing(12); form2.setLabelAlignment(Qt.AlignRight)

        self.insurance_fee = QDoubleSpinBox()
        self.insurance_fee.setRange(0, 9999); self.insurance_fee.setSuffix(' MAD')
        self.insurance_fee.setStyleSheet(FIELD)
        self.transport_fee = QDoubleSpinBox()
        self.transport_fee.setRange(0, 9999); self.transport_fee.setSuffix(' MAD')
        self.transport_fee.setStyleSheet(FIELD)

        for label, widget, hint in [
            ('Frais assurance annuelle:', self.insurance_fee, 'Montant payé une fois par an par élève'),
            ('Frais transport mensuel:', self.transport_fee,  'Montant mensuel pour les abonnés transport'),
        ]:
            row = QVBoxLayout(); row.setSpacing(4)
            row.addWidget(widget)
            hint_lbl = QLabel(hint); hint_lbl.setStyleSheet(f'color: #9CA3AF; font-size: 11px; background: transparent;')
            row.addWidget(hint_lbl)
            w = QWidget(); w.setLayout(row); w.setStyleSheet('background: transparent;')
            form2.addRow(flbl(label), w)
        fees_layout.addLayout(form2)
        layout.addWidget(fees_card)

        # ── Credentials reminder card ─────────────────────────────────
        cred_card = QFrame()
        cred_card.setStyleSheet(f'QFrame {{ background: {PRIMARY_LIGHT}; border: 1px solid #C7D2FE; border-radius: 14px; }}')
        ccl = QVBoxLayout(cred_card); ccl.setContentsMargins(24, 18, 24, 18); ccl.setSpacing(8)
        ct = QLabel('🔐  Comptes utilisateurs')
        ct.setStyleSheet(f'color: {PRIMARY}; font-size: 13px; font-weight: 700; background: transparent;')
        ccl.addWidget(ct)
        for user, role, pwd in [('admin','Administrateur','admin123'), ('comptable','Comptable','compta123'), ('secretaire','Secrétaire','secr123')]:
            row = QHBoxLayout()
            ul = QLabel(f'<b>{user}</b>'); ul.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 12px; background: transparent; min-width: 100px;')
            rl = QLabel(role); rl.setStyleSheet(f'color: {TEXT_SUB}; font-size: 12px; background: transparent; min-width: 120px;')
            pl = QLabel(f'Mot de passe: <code>{pwd}</code>'); pl.setStyleSheet(f'color: #6D28D9; font-size: 12px; background: transparent;')
            row.addWidget(ul); row.addWidget(rl); row.addWidget(pl); row.addStretch()
            w = QWidget(); w.setLayout(row); w.setStyleSheet('background: transparent;')
            ccl.addWidget(w)
        layout.addWidget(cred_card)

        # ── Save button ──────────────────────────────────────────────
        save_row = QHBoxLayout()
        save_btn = QPushButton('💾  Enregistrer les paramètres')
        save_btn.setFixedHeight(48); save_btn.setCursor(Qt.PointingHandCursor)
        save_btn.setStyleSheet(BTN); save_btn.clicked.connect(self._save_settings)
        save_row.addStretch(); save_row.addWidget(save_btn)
        layout.addLayout(save_row)

        # ── Version footer ────────────────────────────────────────────
        ver = QLabel('Le Schéma SGS v1.0.0  ·  Système de Gestion Scolaire  ·  © 2025 — Tous droits réservés')
        ver.setAlignment(Qt.AlignCenter)
        ver.setStyleSheet(f'color: #D1D5DB; font-size: 11px; background: transparent;')
        layout.addWidget(ver)
        layout.addStretch()

        scroll.setWidget(container)
        ol = QVBoxLayout(self); ol.setContentsMargins(0,0,0,0); ol.addWidget(scroll)

    def _load_settings(self):
        def get(key, default=''):
            s = self.session.query(Setting).filter_by(key=key).first()
            return s.value if s else default
        self.school_name.setText(get('school_name', 'Le Schéma'))
        self.school_address.setText(get('school_address', ''))
        self.school_phone.setText(get('school_phone', ''))
        self.school_email.setText(get('school_email', ''))
        try: self.insurance_fee.setValue(float(get('insurance_fee', '500')))
        except: self.insurance_fee.setValue(500)
        try: self.transport_fee.setValue(float(get('transport_fee', '300')))
        except: self.transport_fee.setValue(300)

    def _save_settings(self):
        def set_val(key, value):
            s = self.session.query(Setting).filter_by(key=key).first()
            if s: s.value = value
            else: self.session.add(Setting(key=key, value=value))
        set_val('school_name',    self.school_name.text())
        set_val('school_address', self.school_address.text())
        set_val('school_phone',   self.school_phone.text())
        set_val('school_email',   self.school_email.text())
        set_val('insurance_fee',  str(self.insurance_fee.value()))
        set_val('transport_fee',  str(self.transport_fee.value()))
        self.session.commit()

        # Success toast
        msg = QMessageBox(self)
        msg.setWindowTitle('Paramètres sauvegardés')
        msg.setText('✅  Paramètres enregistrés avec succès !')
        msg.setStyleSheet(f'QMessageBox {{ background: white; }} QLabel {{ color: {TEXT_MAIN}; font-size: 13px; }}')
        msg.exec()
