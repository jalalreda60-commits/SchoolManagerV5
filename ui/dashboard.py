import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame,
    QGridLayout, QScrollArea, QSizePolicy, QPushButton)
from PySide6.QtCore import Qt
from datetime import datetime

try:
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
    from matplotlib.figure import Figure
    HAS_MPL = True
except:
    HAS_MPL = False

from themes.style import (PRIMARY, PRIMARY_LIGHT, SUCCESS, SUCCESS_LIGHT, DANGER,
    DANGER_LIGHT, WARNING, WARNING_LIGHT, INFO, INFO_LIGHT, PURPLE, PURPLE_LIGHT,
    PINK, PINK_LIGHT, TEAL, TEAL_LIGHT, BG_CARD, BORDER, TEXT_MAIN, TEXT_SUB)


def stat_card(icon, label, value, accent, accent_light):
    card = QFrame()
    card.setObjectName('stat_card')
    card.setMinimumHeight(108)
    card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
    card.setStyleSheet(f'''
        QFrame#stat_card {{
            background: {BG_CARD};
            border: 1px solid {BORDER};
            border-radius: 14px;
        }}
        QFrame#stat_card:hover {{
            border-color: {accent};
            background: {accent_light};
        }}
    ''')
    layout = QVBoxLayout(card)
    layout.setContentsMargins(20, 16, 20, 16)
    layout.setSpacing(8)

    # Icon pill
    top = QHBoxLayout()
    pill = QLabel(icon)
    pill.setFixedSize(38, 38)
    pill.setAlignment(Qt.AlignCenter)
    pill.setStyleSheet(f'background: {accent_light}; border-radius: 10px; font-size: 18px;')
    top.addWidget(pill)
    top.addStretch()

    val_lbl = QLabel(str(value))
    val_lbl.setStyleSheet(f'font-size: 26px; font-weight: 800; color: {TEXT_MAIN}; background: transparent;')
    top.addWidget(val_lbl)

    lbl = QLabel(label)
    lbl.setStyleSheet(f'font-size: 12px; font-weight: 500; color: {TEXT_SUB}; background: transparent;')

    layout.addLayout(top)
    layout.addWidget(lbl)
    card._val = val_lbl
    return card


class DashboardWidget(QWidget):
    def __init__(self, session):
        super().__init__()
        self.session = session
        self.setStyleSheet('background: transparent;')
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet('QScrollArea { border: none; background: transparent; } QScrollBar:vertical { width: 6px; }')

        container = QWidget()
        container.setStyleSheet('background: transparent;')
        self.vl = QVBoxLayout(container)
        self.vl.setContentsMargins(28, 24, 28, 28)
        self.vl.setSpacing(24)

        # Greeting row
        greet_row = QHBoxLayout()
        from datetime import datetime
        hour = datetime.now().hour
        greeting = 'Bonjour' if hour < 12 else ('Bon après-midi' if hour < 18 else 'Bonsoir')
        greet = QLabel(f'{greeting} ☀️')
        greet.setStyleSheet('color: #1A1D2E; font-size: 22px; font-weight: 800; background: transparent;')
        sub = QLabel(datetime.now().strftime('%A %d %B %Y'))
        sub.setStyleSheet('color: #9CA3AF; font-size: 12px; background: transparent;')
        greet_col = QVBoxLayout()
        greet_col.setSpacing(2)
        greet_col.addWidget(greet)
        greet_col.addWidget(sub)
        greet_row.addLayout(greet_col)
        greet_row.addStretch()
        self.vl.addLayout(greet_row)

        # Stats grid
        self.stats_grid = QGridLayout()
        self.stats_grid.setSpacing(14)
        self.vl.addLayout(self.stats_grid)

        # Charts row
        if HAS_MPL:
            charts_row = QHBoxLayout()
            charts_row.setSpacing(16)
            self.rev_frame, self.rev_layout = self._chart_card('📈  Revenus mensuels')
            self.cls_frame, self.cls_layout = self._chart_card('🎓  Répartition par classe')
            charts_row.addWidget(self.rev_frame, 3)
            charts_row.addWidget(self.cls_frame, 2)
            self.vl.addLayout(charts_row)

        # Notifications
        self.notif_frame = QFrame()
        self.notif_frame.setStyleSheet(f'''
            QFrame {{ background: {BG_CARD}; border: 1px solid {BORDER};
                border-radius: 14px; }}
        ''')
        nfl = QVBoxLayout(self.notif_frame)
        nfl.setContentsMargins(20, 16, 20, 16)
        nfl.setSpacing(10)
        nt = QLabel('🔔  Alertes & Notifications')
        nt.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 14px; font-weight: 700; background: transparent;')
        nfl.addWidget(nt)
        self.notif_inner = QVBoxLayout()
        self.notif_inner.setSpacing(6)
        nfl.addLayout(self.notif_inner)
        self.vl.addWidget(self.notif_frame)
        self.vl.addStretch()

        scroll.setWidget(container)
        ol = QVBoxLayout(self)
        ol.setContentsMargins(0, 0, 0, 0)
        ol.addWidget(scroll)

    def _chart_card(self, title):
        frame = QFrame()
        frame.setStyleSheet(f'''
            QFrame {{ background: {BG_CARD}; border: 1px solid {BORDER};
                border-radius: 14px; }}
        ''')
        frame.setMinimumHeight(260)
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)
        t = QLabel(title)
        t.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 13px; font-weight: 700; background: transparent;')
        layout.addWidget(t)
        placeholder = QLabel('Chargement...')
        placeholder.setAlignment(Qt.AlignCenter)
        placeholder.setStyleSheet(f'color: #D1D5DB; font-size: 13px; background: transparent;')
        layout.addWidget(placeholder)
        frame._ph = placeholder
        return frame, layout

    def _load_data(self):
        from models.database import Student, Payment, Employee, Expense
        try:
            n_students = self.session.query(Student).filter_by(active=True).count()
            n_transport = self.session.query(Student).filter_by(active=True, transport=True).count()
            n_teachers = self.session.query(Employee).filter_by(active=True, role='teacher').count()
            n_staff = self.session.query(Employee).filter_by(active=True).count()
            year = datetime.now().year; month = datetime.now().month
            payments = self.session.query(Payment).all()
            monthly_rev = sum(p.amount for p in payments if p.payment_date and
                              p.payment_date.month == month and p.payment_date.year == year)
            yearly_rev = sum(p.amount for p in payments if p.payment_date and p.payment_date.year == year)
            expenses = [e for e in self.session.query(Expense).all() if e.date and e.date.year == year]
            yearly_exp = sum(e.amount for e in expenses)
            profit = yearly_rev - yearly_exp
        except:
            n_students=n_transport=n_teachers=n_staff=0
            monthly_rev=yearly_rev=yearly_exp=profit=0
            payments=[]

        cards = [
            ('🎓', 'Élèves inscrits',     n_students,              PRIMARY,  PRIMARY_LIGHT),
            ('💰', 'Revenus ce mois',      f'{monthly_rev:.0f} MAD', SUCCESS,  SUCCESS_LIGHT),
            ('📊', 'Revenus annuels',      f'{yearly_rev:.0f} MAD',  PURPLE,   PURPLE_LIGHT),
            ('💸', 'Dépenses annuelles',   f'{yearly_exp:.0f} MAD',  DANGER,   DANGER_LIGHT),
            ('📈', 'Bénéfice net',         f'{profit:.0f} MAD',      TEAL,     TEAL_LIGHT),
            ('🚌', 'Abonnés transport',    n_transport,              INFO,     INFO_LIGHT),
            ('👨‍🏫', 'Enseignants',        n_teachers,              WARNING,  WARNING_LIGHT),
            ('👥', 'Personnel total',      n_staff,                  PINK,     PINK_LIGHT),
        ]

        for i in reversed(range(self.stats_grid.count())):
            w = self.stats_grid.itemAt(i).widget()
            if w: w.setParent(None)

        for idx, args in enumerate(cards):
            card = stat_card(*args)
            self.stats_grid.addWidget(card, idx // 4, idx % 4)

        if HAS_MPL:
            self._draw_revenue(payments)
            self._draw_classes()
        self._draw_notifications()

    def _draw_revenue(self, payments):
        if self.rev_frame._ph:
            self.rev_frame._ph.setParent(None)
            self.rev_frame._ph = None

        fig = Figure(figsize=(6, 3), facecolor='white')
        ax = fig.add_subplot(111)
        ax.set_facecolor('white')

        year = datetime.now().year
        labels = ['Sep','Oct','Nov','Déc','Jan','Fév','Mar','Avr','Mai','Jun','Jul','Aoû']
        months = list(range(1, 13))
        vals = [sum(p.amount for p in payments if p.payment_date and
                    p.payment_date.month == m and p.payment_date.year == year) for m in months]

        # Area fill
        ax.fill_between(range(12), vals, alpha=0.12, color='#4F46E5')
        ax.plot(range(12), vals, color='#4F46E5', linewidth=2.5, marker='o',
                markersize=5, markerfacecolor='white', markeredgecolor='#4F46E5', markeredgewidth=2)
        ax.set_xticks(range(12))
        ax.set_xticklabels(labels, fontsize=9, color='#9CA3AF')
        ax.yaxis.set_tick_params(labelcolor='#9CA3AF', labelsize=9)
        for spine in ax.spines.values():
            spine.set_visible(False)
        ax.yaxis.grid(True, color='#F3F4F8', linewidth=1)
        ax.set_axisbelow(True)
        fig.tight_layout(pad=1.5)

        canvas = FigureCanvas(fig)
        canvas.setStyleSheet('background: white;')
        self.rev_layout.addWidget(canvas)

    def _draw_classes(self):
        from models.database import Student
        from themes.style import CLASSES
        if self.cls_frame._ph:
            self.cls_frame._ph.setParent(None)
            self.cls_frame._ph = None

        counts, labels = [], []
        for cls in CLASSES:
            c = self.session.query(Student).filter_by(class_name=cls, active=True).count()
            if c > 0:
                counts.append(c); labels.append(cls)
        if not counts:
            counts, labels = [1], ['Aucun']

        fig = Figure(figsize=(4, 3), facecolor='white')
        ax = fig.add_subplot(111)
        palette = ['#4F46E5','#10B981','#F59E0B','#EF4444','#8B5CF6',
                   '#14B8A6','#EC4899','#3B82F6','#6D28D9','#059669']
        wedges, texts, autotexts = ax.pie(
            counts, labels=labels, autopct='%1.0f%%',
            colors=palette[:len(counts)],
            textprops={'fontsize': 8, 'color': '#374151'},
            pctdistance=0.82,
            wedgeprops={'linewidth': 2, 'edgecolor': 'white'}
        )
        for at in autotexts:
            at.set_fontsize(7); at.set_color('#374151')
        fig.tight_layout(pad=0.5)

        canvas = FigureCanvas(fig)
        canvas.setStyleSheet('background: white;')
        self.cls_layout.addWidget(canvas)

    def _draw_notifications(self):
        from models.database import Student
        for i in reversed(range(self.notif_inner.count())):
            w = self.notif_inner.itemAt(i).widget()
            if w: w.setParent(None)

        notifs = []
        try:
            no_ins = self.session.query(Student).filter_by(active=True, insurance_paid=False).count()
            if no_ins:
                notifs.append(('⚠️', f'{no_ins} élèves sans assurance payée',   WARNING, WARNING_LIGHT))
            transport_n = self.session.query(Student).filter_by(active=True, transport=True).count()
            notifs.append(('🚌', f'{transport_n} élèves abonnés au transport',  INFO,    INFO_LIGHT))
            total = self.session.query(Student).filter_by(active=True).count()
            notifs.append(('🎓', f'{total} élèves actifs cette année scolaire', SUCCESS, SUCCESS_LIGHT))
        except:
            pass

        if not notifs:
            notifs = [('✅', 'Aucune alerte — tout est en ordre', SUCCESS, SUCCESS_LIGHT)]

        for icon, msg, color, light in notifs:
            row = QFrame()
            row.setStyleSheet(f'''
                QFrame {{ background: {light}; border-radius: 10px; border-left: 3px solid {color}; }}
            ''')
            rl = QHBoxLayout(row)
            rl.setContentsMargins(14, 10, 14, 10)
            rl.setSpacing(10)
            il = QLabel(icon); il.setStyleSheet('font-size: 16px; background: transparent;')
            ml = QLabel(msg); ml.setStyleSheet(f'color: {TEXT_MAIN}; font-size: 12px; font-weight: 500; background: transparent;')
            rl.addWidget(il); rl.addWidget(ml); rl.addStretch()
            self.notif_inner.addWidget(row)

    def refresh(self):
        self._load_data()
