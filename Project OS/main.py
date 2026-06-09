import sys
import math
import random
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QPushButton, QLabel, QFrame,
                             QStatusBar, QMessageBox, QGraphicsDropShadowEffect)
from PyQt5.QtCore import Qt, QTimer, QDateTime, QPointF, QRectF
from PyQt5.QtGui import (QFont, QColor, QPainter, QLinearGradient, QRadialGradient,
                         QPen, QBrush, QPolygonF)

from styles import MAIN_STYLESHEET
from file_system import FileSystem
from terminal import Terminal
from file_manager import FileManager
from process_manager import ProcessManager
from memory_manager import MemoryManager
from io_manager import IOManager
from settings import Settings


class StormBackground(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.drops = []
        self._init_rain(400)
        self.clouds = []
        self._init_clouds(10)
        self.swirl_angle = 0.0
        self.lightning_lines = []
        self.lightning_alpha = 0

        self.anim_timer = QTimer()
        self.anim_timer.timeout.connect(self._tick)
        self.anim_timer.start(25)

        self.bolt_timer = QTimer()
        self.bolt_timer.timeout.connect(self._spawn_lightning)
        self.bolt_timer.start(3800)

    def _init_rain(self, n):
        w, h = max(self.width(), 1280), max(self.height(), 760)
        self.drops = []
        for _ in range(n):
            self.drops.append([
                random.randint(-60, w + 60),
                random.randint(-h, h),
                random.randint(18, 46),
                random.uniform(8, 20),
                random.randint(80, 185),
            ])

    def _init_clouds(self, n):
        w = max(self.width(), 1280)
        self.clouds = []
        for i in range(n):
            self.clouds.append([
                random.randint(-200, w),
                random.randint(0, 260),
                random.randint(260, 520),
                random.randint(90, 165),
                random.uniform(0.15, 0.55),
                random.randint(130, 200),
            ])

    def _tick(self):
        w = max(self.width(), 1)
        h = max(self.height(), 1)
        for d in self.drops:
            d[1] += d[3]
            d[0] += d[3] * 0.45
            if d[1] > h + 20 or d[0] > w + 60:
                d[0] = random.randint(-60, w)
                d[1] = random.randint(-100, -10)
        for c in self.clouds:
            c[0] += c[4]
            if c[0] > w + 50:
                c[0] = -c[2] - 10
                c[1] = random.randint(0, 260)
        self.swirl_angle += 0.6
        if self.lightning_alpha > 0:
            self.lightning_alpha = max(0, self.lightning_alpha - 12)
        self.update()

    def _spawn_lightning(self):
        w, h = max(self.width(), 1), max(self.height(), 1)
        cx = random.randint(int(w * 0.38), int(w * 0.72))
        lines, x, y = [], cx, 0
        while y < h * 0.68:
            nx = x + random.randint(-45, 45)
            ny = y + random.randint(30, 75)
            lines.append((x, y, nx, ny))
            x, y = nx, ny
        self.lightning_lines = lines
        self.lightning_alpha = 210

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, h = self.width(), self.height()

        # dark background
        bg = QLinearGradient(0, 0, w, h)
        bg.setColorAt(0.00, QColor(3,  4, 16))
        bg.setColorAt(0.45, QColor(5,  6, 22))
        bg.setColorAt(0.85, QColor(4,  3, 18))
        bg.setColorAt(1.00, QColor(2,  2, 10))
        p.fillRect(0, 0, w, h, bg)

        # subtle ambient glow
        glow = QRadialGradient(w * 0.50, h * 0.35, h * 0.48)
        glow.setColorAt(0.0, QColor(0, 55, 130, 45))
        glow.setColorAt(1.0, QColor(0,  0,   0,  0))
        p.fillRect(0, 0, w, h, glow)

        # clouds first (behind tornado)
        for c in self.clouds:
            cx2, cy2, cw, ch, _, ca = c
            self._draw_cloud(p, cx2, cy2, cw, ch, int(ca))

        # tornado — centred, medium size, top area of screen
        tornado_h = h * 0.58
        self._draw_tornado(p, w * 0.62, h * 0.14, tornado_h)

        # rain — full screen, blue
        for d in self.drops:
            rx, ry, rl, _, ra = d
            rain_pen = QPen(QColor(80, 155, 255, ra))
            rain_pen.setWidthF(1.0)
            p.setPen(rain_pen)
            dx = int(rl * 0.45)
            p.drawLine(int(rx), int(ry), int(rx + dx), int(ry + rl))

        # lightning
        if self.lightning_alpha > 0:
            gp = QPen(QColor(0, 210, 255, self.lightning_alpha // 5))
            gp.setWidth(11)
            p.setPen(gp)
            for x1, y1, x2, y2 in self.lightning_lines:
                p.drawLine(x1, y1, x2, y2)
            bp = QPen(QColor(200, 240, 255, self.lightning_alpha))
            bp.setWidth(2)
            p.setPen(bp)
            for x1, y1, x2, y2 in self.lightning_lines:
                p.drawLine(x1, y1, x2, y2)

        p.end()

    def _draw_cloud(self, p, x, y, w, h, alpha):
        p.setPen(Qt.NoPen)
        for ox, oy, r in [
            (0,        h * 0.5, h * 0.62),
            (w * 0.22, h * 0.3, h * 0.58),
            (w * 0.45, h * 0.2, h * 0.65),
            (w * 0.68, h * 0.3, h * 0.58),
            (w * 0.9,  h * 0.5, h * 0.55),
            (w * 0.5,  h * 0.6, h * 0.50),
        ]:
            c = QRadialGradient(x + ox, y + oy, r)
            c.setColorAt(0.0, QColor(18, 22, 65, alpha))
            c.setColorAt(0.5, QColor(11, 14, 46, int(alpha * 0.68)))
            c.setColorAt(1.0, QColor(0,   0,  0, 0))
            p.setBrush(QBrush(c))
            p.drawEllipse(QPointF(x + ox, y + oy), r, r * 0.60)

    def _draw_tornado(self, p, cx, top_y, height):
        """
        Real tornado look:
        - Wide horizontal wind rings at top, narrowing to a tip at bottom
        - Each ring is a flat ellipse that rotates/drifts as it animates
        - Outer edge lines define the cone silhouette
        """
        n_rings  = 52
        max_rx   = height * 0.40    # half-width of opening at top
        tip_y    = top_y + height   # bottom tip

        p.setBrush(Qt.NoBrush)

        # ── translucent cone fill ──────────────────────────
        cone = QPolygonF()
        steps = 80
        for i in range(steps + 1):
            t = i / steps
            rx = max_rx * max(0.012, (1.0 - t) ** 0.60)
            cone.append(QPointF(cx - rx, top_y + t * height))
        for i in range(steps, -1, -1):
            t = i / steps
            rx = max_rx * max(0.012, (1.0 - t) ** 0.60)
            cone.append(QPointF(cx + rx, top_y + t * height))

        cone_g = QLinearGradient(cx, top_y, cx, tip_y)
        cone_g.setColorAt(0.00, QColor(55,  58,  68,  60))
        cone_g.setColorAt(0.40, QColor(45,  48,  58,  75))
        cone_g.setColorAt(0.80, QColor(35,  37,  45,  85))
        cone_g.setColorAt(1.00, QColor(20,  22,  28,  50))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(cone_g))
        p.drawPolygon(cone)

        # ── horizontal wind rings ──────────────────────────
        for i in range(n_rings):
            t      = i / (n_rings - 1)
            y      = top_y + t * height
            rx     = max_rx * max(0.014, (1.0 - t) ** 0.60)
            ry     = rx * (0.10 + 0.06 * (1.0 - t))   # ring flatness

            # animate: ring drifts left/right as angle changes
            phase  = math.radians(self.swirl_angle * 0.85 + t * 540)
            drift  = rx * 0.28 * math.sin(phase)

            # opacity + thickness decrease toward tip
            alpha  = int(210 * (0.18 + 0.82 * (1.0 - t * 0.60)))
            lw     = max(0.5, (1.0 - t) * 2.6)

            # glow ring (wider, transparent)
            gpen = QPen(QColor(150, 155, 165, alpha // 7))
            gpen.setWidthF(lw * 5)
            p.setPen(gpen)
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(cx + drift, y), rx, ry)

            # core bright ring
            rpen = QPen(QColor(180, 185, 195, alpha))
            rpen.setWidthF(lw)
            p.setPen(rpen)
            p.drawEllipse(QPointF(cx + drift, y), rx, ry)

        # ── ground-touch tip glow ───────────────────────────
        tip_g = QRadialGradient(cx, tip_y, max_rx * 0.22)
        tip_g.setColorAt(0.0, QColor(160, 165, 175, 110))
        tip_g.setColorAt(1.0, QColor(0,     0,   0,   0))
        p.setPen(Qt.NoPen)
        p.setBrush(QBrush(tip_g))
        p.drawEllipse(QPointF(cx, tip_y), max_rx * 0.22, max_rx * 0.07)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._init_rain(400)
        self._init_clouds(10)


class GlassCard(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QFrame {
                background-color: rgba(14, 10, 32, 175);
                border: 1px solid rgba(124, 58, 237, 75);
                border-radius: 16px;
            }
        """)


class LightningIcon(QWidget):
    def __init__(self, size=40, color="#A855F7", glow=True, parent=None):
        super().__init__(parent)
        self.icon_size = size
        self.color = QColor(color)
        self.do_glow = glow
        self.setFixedSize(size, size)
        self.setAttribute(Qt.WA_TranslucentBackground)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s = self.icon_size
        pts = QPolygonF([
            QPointF(s * 0.62, 0.04 * s),
            QPointF(s * 0.30, 0.50 * s),
            QPointF(s * 0.52, 0.50 * s),
            QPointF(s * 0.38, 0.96 * s),
            QPointF(s * 0.70, 0.45 * s),
            QPointF(s * 0.48, 0.45 * s),
        ])
        if self.do_glow:
            g = QColor(self.color)
            g.setAlpha(45)
            p.setBrush(QBrush(g))
            p.setPen(Qt.NoPen)
            p.drawPolygon(pts)
        p.setBrush(QBrush(self.color))
        p.setPen(Qt.NoPen)
        p.drawPolygon(pts)
        p.end()


class AppIcon(QWidget):
    def __init__(self, emoji, label, handler, parent=None):
        super().__init__(parent)
        self.setFixedSize(96, 100)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        layout.setAlignment(Qt.AlignCenter)

        btn = QPushButton(emoji)
        btn.setFixedSize(72, 72)
        btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(20, 14, 48, 210);
                border: 1.5px solid rgba(124, 58, 237, 130);
                border-radius: 20px;
                font-size: 32px;
            }
            QPushButton:hover {
                background-color: rgba(93, 33, 182, 200);
                border: 1.5px solid #A855F7;
            }
            QPushButton:pressed {
                background-color: #7C3AED;
                border: 1.5px solid #C084FC;
            }
        """)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(28)
        shadow.setColor(QColor(124, 58, 237, 130))
        shadow.setOffset(0, 4)
        btn.setGraphicsEffect(shadow)
        btn.clicked.connect(handler)

        lbl = QLabel(label)
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("""
            color: #C4B5FD;
            font-size: 10px;
            font-weight: 600;
            letter-spacing: 1px;
            background: transparent;
        """)

        layout.addWidget(btn, alignment=Qt.AlignCenter)
        layout.addWidget(lbl)


class DesktopWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.fs = FileSystem()
        self.windows = {}
        self.init_ui()
        self.setStyleSheet(MAIN_STYLESHEET)

    def init_ui(self):
        self.setWindowTitle("STORM OS — Powered by Nature. Driven by Storm.")
        self.setGeometry(80, 40, 1280, 760)
        self.setMinimumSize(960, 620)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.desktop = QWidget()
        self.desktop.setStyleSheet("background: transparent;")

        self.bg = StormBackground(self.desktop)
        self.bg.lower()

        desk_layout = QVBoxLayout(self.desktop)
        desk_layout.setContentsMargins(0, 0, 0, 0)
        desk_layout.setSpacing(0)
        desk_layout.addWidget(self._build_topbar())
        desk_layout.addWidget(self._build_content(), 1)

        root.addWidget(self.desktop, 1)
        root.addWidget(self._build_taskbar())

        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background-color: #050510;
                color: #4B3F72;
                border-top: 1px solid #1A1040;
                font-size: 11px;
                padding: 2px 8px;
            }
        """)
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("⚡  STORM OS v1.0  |  System Ready")

    def _build_topbar(self):
        bar = QWidget()
        bar.setFixedHeight(40)
        bar.setStyleSheet("""
            QWidget {
                background-color: rgba(7, 5, 18, 210);
                border-bottom: 1px solid rgba(93, 33, 182, 70);
            }
        """)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(18, 0, 18, 0)
        lay.setSpacing(10)

        bolt_sm = LightningIcon(size=20, color="#A855F7", glow=False)
        logo = QLabel("STORM")
        logo.setStyleSheet("color: #C4B5FD; font-size: 13px; font-weight: 800; letter-spacing: 4px; background: transparent;")
        lay.addWidget(bolt_sm)
        lay.addWidget(logo)
        lay.addStretch()

        self.clock_lbl = QLabel()
        self.clock_lbl.setStyleSheet("color: #E9D5FF; font-size: 13px; font-weight: 600; background: transparent; letter-spacing: 1px;")
        lay.addWidget(self.clock_lbl)
        lay.addStretch()

        for ic in ["☁", "🔊", "📶", "🔋"]:
            l = QLabel(ic)
            l.setStyleSheet("color: #6B7280; font-size: 14px; background: transparent;")
            lay.addWidget(l)

        self.clock_timer = QTimer()
        self.clock_timer.timeout.connect(self._tick_clock)
        self.clock_timer.start(1000)
        self._tick_clock()
        return bar

    def _tick_clock(self):
        self.clock_lbl.setText(QDateTime.currentDateTime().toString("hh:mm AP"))

    def _build_content(self):
        area = QWidget()
        area.setStyleSheet("background: transparent;")
        lay = QHBoxLayout(area)
        lay.setContentsMargins(32, 22, 32, 18)
        lay.setSpacing(24)
        lay.addWidget(self._build_left_card())
        lay.addWidget(self._build_center(), 1)
        return area

    def _build_left_card(self):
        card = GlassCard()
        card.setFixedWidth(300)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(24, 26, 24, 26)
        lay.setSpacing(12)

        sub = QLabel("WELCOME TO")
        sub.setStyleSheet("color: #7C3AED; font-size: 10px; font-weight: 700; letter-spacing: 3px; background: transparent;")
        lay.addWidget(sub)

        title = QLabel("STORM")
        title.setStyleSheet("color: #A855F7; font-size: 30px; font-weight: 800; letter-spacing: 7px; background: transparent;")
        lay.addWidget(title)

        line = QFrame()
        line.setFixedHeight(2)
        line.setStyleSheet("background-color: #5B21B6; border-radius: 1px;")
        lay.addWidget(line)

        desc = QLabel("A system built for power,\ndesigned for endurance,\ninspired by the storm.")
        desc.setStyleSheet("color: #9CA3AF; font-size: 12px; background: transparent;")
        desc.setWordWrap(True)
        lay.addWidget(desc)

        lay.addSpacing(6)

        for icon, t, s in [
            ("☁", "STABLE AS THE SKY",   "Reliable. Secure. Always ready."),
            ("⚡", "FAST LIKE THE WIND",  "Performance without limits."),
            ("🌀", "STRONG LIKE A STORM", "Built to handle anything."),
        ]:
            row = QWidget()
            row.setStyleSheet("background: transparent;")
            rl = QHBoxLayout(row)
            rl.setContentsMargins(0, 0, 0, 0)
            rl.setSpacing(12)
            il = QLabel(icon)
            il.setFixedSize(34, 34)
            il.setAlignment(Qt.AlignCenter)
            il.setStyleSheet("""
                background-color: rgba(93, 33, 182, 70);
                border: 1px solid rgba(124, 58, 237, 90);
                border-radius: 9px;
                font-size: 17px;
            """)
            rl.addWidget(il)
            col = QVBoxLayout()
            col.setSpacing(1)
            tl = QLabel(t)
            tl.setStyleSheet("color: #C4B5FD; font-size: 10px; font-weight: 700; letter-spacing: 1px; background: transparent;")
            sl = QLabel(s)
            sl.setStyleSheet("color: #6B7280; font-size: 10px; background: transparent;")
            col.addWidget(tl)
            col.addWidget(sl)
            rl.addLayout(col)
            lay.addWidget(row)

        lay.addStretch()
        return card

    def _build_center(self):
        center = QWidget()
        center.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(center)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.setAlignment(Qt.AlignCenter)

        bolt = LightningIcon(size=115, color="#A855F7", glow=True)
        sh = QGraphicsDropShadowEffect()
        sh.setBlurRadius(70)
        sh.setColor(QColor(168, 85, 247, 170))
        sh.setOffset(0, 0)
        bolt.setGraphicsEffect(sh)
        lay.addWidget(bolt, alignment=Qt.AlignCenter)
        lay.addSpacing(8)

        storm_lbl = QLabel("S T O R M")
        storm_lbl.setStyleSheet("color: #F0E6FF; font-size: 40px; font-weight: 800; letter-spacing: 14px; background: transparent;")
        storm_lbl.setAlignment(Qt.AlignCenter)
        lay.addWidget(storm_lbl)

        tagline = QLabel("POWERED BY NATURE.  DRIVEN BY STORM.")
        tagline.setStyleSheet("color: #4B3F72; font-size: 10px; letter-spacing: 3px; background: transparent;")
        tagline.setAlignment(Qt.AlignCenter)
        lay.addWidget(tagline)

        lay.addSpacing(28)

        apps = [
            ("💻", "Terminal",  self.open_terminal),
            ("📁", "Files",     self.open_file_manager),
            ("⚙️", "Processes", self.open_process_manager),
            ("🧠", "Memory",    self.open_memory_manager),
            ("🔌", "Devices",   self.open_io_manager),
            ("🔧", "Settings",  self.open_settings),
        ]

        icons_container = QWidget()
        icons_container.setStyleSheet("background: transparent;")
        grid_lay = QVBoxLayout(icons_container)
        grid_lay.setSpacing(12)
        grid_lay.setContentsMargins(0, 0, 0, 0)
        grid_lay.setAlignment(Qt.AlignCenter)

        for row_idx in range(2):
            row_w = QWidget()
            row_w.setStyleSheet("background: transparent;")
            row_lay = QHBoxLayout(row_w)
            row_lay.setSpacing(20)
            row_lay.setContentsMargins(0, 0, 0, 0)
            row_lay.setAlignment(Qt.AlignCenter)
            for col_idx in range(3):
                emoji, label, fn = apps[row_idx * 3 + col_idx]
                row_lay.addWidget(AppIcon(emoji, label, fn))
            grid_lay.addWidget(row_w, alignment=Qt.AlignCenter)

        lay.addWidget(icons_container, alignment=Qt.AlignCenter)
        lay.addStretch()

        q1 = QLabel("THE STORM DOESN'T COME TO DESTROY,")
        q1.setStyleSheet("color: #4B3F72; font-size: 10px; letter-spacing: 2px; background: transparent;")
        q1.setAlignment(Qt.AlignCenter)
        lay.addWidget(q1)

        q2 = QLabel("IT COMES TO  AWAKEN.")
        q2.setStyleSheet("color: #7C3AED; font-size: 10px; font-weight: 700; letter-spacing: 3px; background: transparent;")
        q2.setAlignment(Qt.AlignCenter)
        lay.addWidget(q2)

        return center

    def _build_taskbar(self):
        bar = QWidget()
        bar.setFixedHeight(52)
        bar.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 rgba(5,8,28,248), stop:1 rgba(2,4,16,255));
                border-top: 1px solid rgba(0, 195, 255, 55);
            }
        """)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(12, 6, 12, 6)
        lay.setSpacing(4)

        # ── STORM button ──
        storm_btn = QPushButton("⚡  STORM")
        storm_btn.setFixedSize(108, 38)
        storm_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 rgba(0,65,145,215), stop:1 rgba(0,32,90,215));
                border: 1px solid rgba(0, 185, 255, 135);
                border-radius: 9px;
                color: #00DEFF;
                font-size: 12px;
                font-weight: 800;
                letter-spacing: 3px;
                padding: 0px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                    stop:0 rgba(0,100,190,235), stop:1 rgba(0,50,130,235));
                border: 1.5px solid #00E5FF;
                color: #fff;
            }
            QPushButton:pressed { background: rgba(0,38,105,245); }
        """)
        sh0 = QGraphicsDropShadowEffect()
        sh0.setBlurRadius(16)
        sh0.setColor(QColor(0, 180, 255, 85))
        sh0.setOffset(0, 2)
        storm_btn.setGraphicsEffect(sh0)
        storm_btn.clicked.connect(self.show_start_menu)
        lay.addWidget(storm_btn)

        sep = QFrame()
        sep.setFrameShape(QFrame.VLine)
        sep.setFixedHeight(26)
        sep.setStyleSheet("background: rgba(0,165,255,38); border: none; margin: 0 3px;")
        lay.addWidget(sep)

        # ── App icon buttons — 44×38 with padding so emoji isn't clipped ──
        for icon, tip, fn in [
            ("💻", "Terminal",        self.open_terminal),
            ("📁", "Files",           self.open_file_manager),
            ("⚙️", "Processes",       self.open_process_manager),
            ("🧠", "Memory Manager",  self.open_memory_manager),
            ("🔌", "I/O Devices",     self.open_io_manager),
        ]:
            b = QPushButton(icon)
            b.setFixedSize(44, 38)
            b.setToolTip(tip)
            # padding-bottom pushes emoji up so it's fully visible
            b.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                        stop:0 rgba(0,32,75,175), stop:1 rgba(0,16,48,175));
                    border: 1px solid rgba(0, 145, 205, 65);
                    border-radius: 9px;
                    font-size: 19px;
                    padding-bottom: 2px;
                    color: white;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0,y1:0,x2:0,y2:1,
                        stop:0 rgba(0,85,175,225), stop:1 rgba(0,48,125,225));
                    border: 1px solid rgba(0, 215, 255, 195);
                }
                QPushButton:pressed {
                    background: rgba(0,32,100,245);
                    border: 1px solid #00E5FF;
                }
            """)
            sh = QGraphicsDropShadowEffect()
            sh.setBlurRadius(12)
            sh.setColor(QColor(0, 180, 255, 55))
            sh.setOffset(0, 2)
            b.setGraphicsEffect(sh)
            b.clicked.connect(fn)
            lay.addWidget(b)

        lay.addStretch()

        self.bar_clock = QLabel()
        self.bar_clock.setStyleSheet(
            "color: rgba(0,185,255,165); font-size: 11px; font-weight: 600;"
            "background: transparent; letter-spacing: 1px;"
        )
        bar_timer = QTimer(bar)
        bar_timer.timeout.connect(self._tick_bar_clock)
        bar_timer.start(1000)
        self._tick_bar_clock()
        lay.addWidget(self.bar_clock)
        return bar

    def _tick_bar_clock(self):
        self.bar_clock.setText(QDateTime.currentDateTime().toString("hh:mm  dd/MM/yyyy"))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'bg'):
            self.bg.setGeometry(0, 0, self.width(), self.height())

    def show_start_menu(self):
        dialog = QMessageBox(self)
        dialog.setWindowTitle("STORM OS — Start")
        dialog.setText(
            "<h2 style='color:#A855F7;letter-spacing:4px;margin:0;'>⚡ STORM OS</h2>"
            "<p style='color:#6B7280;margin-top:4px;'>Powered by Nature. Driven by Storm.</p>"
            "<hr style='border-color:#2D1B5E;'>"
            "<p style='color:#C4B5FD;'><b>Applications:</b></p>"
            "<ul style='color:#9CA3AF;'>"
            "<li>💻 Terminal</li><li>📁 File Manager</li><li>⚙️ Process Manager</li>"
            "<li>🧠 Memory Manager</li><li>🔌 I/O Devices</li><li>🔧 Settings</li>"
            "</ul>"
        )
        dialog.setStyleSheet("""
            QMessageBox { background-color: #0D0D1E; color: #F0E6FF; }
            QLabel { color: #F0E6FF; background: transparent; }
            QPushButton { background-color: #1A1A30; border: 1px solid #2D1B5E; border-radius: 7px; color: #C4B5FD; padding: 6px 20px; font-size: 12px; }
            QPushButton:hover { background-color: #5B21B6; color: white; border-color: #A855F7; }
        """)

        shutdown_btn = dialog.addButton("🔴  Shutdown", QMessageBox.DestructiveRole)
        shutdown_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(127, 29, 29, 180);
                border: 1px solid #7F1D1D;
                border-radius: 7px;
                color: #FCA5A5;
                padding: 6px 20px;
                font-size: 12px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #991B1B; color: white; border-color: #EF4444; }
        """)
        dialog.addButton("✖  Close", QMessageBox.RejectRole)
        dialog.exec_()

        if dialog.clickedButton() == shutdown_btn:
            self._shutdown()

    def _shutdown(self):
        confirm = QMessageBox(self)
        confirm.setWindowTitle("Shutdown — STORM OS")
        confirm.setText(
            "<h3 style='color:#FCA5A5;'>🔴 Shutdown STORM OS?</h3>"
            "<p style='color:#9CA3AF;'>All unsaved data will be lost.</p>"
        )
        confirm.setStyleSheet("""
            QMessageBox { background-color: #0D0D1E; }
            QLabel { color: #F0E6FF; background: transparent; }
            QPushButton { background-color: #1A1A30; border: 1px solid #2D1B5E; border-radius: 7px; color: #C4B5FD; padding: 6px 20px; font-size: 12px; }
            QPushButton:hover { background-color: #5B21B6; color: white; }
        """)
        yes_btn = confirm.addButton("Yes, Shutdown", QMessageBox.YesRole)
        yes_btn.setStyleSheet("""
            QPushButton {
                background-color: #7F1D1D; border: 1px solid #EF4444; border-radius: 7px;
                color: #FCA5A5; padding: 6px 20px; font-size: 12px; font-weight: 700;
            }
            QPushButton:hover { background-color: #991B1B; color: white; }
        """)
        confirm.addButton("Cancel", QMessageBox.NoRole)
        confirm.exec_()
        if confirm.clickedButton() == yes_btn:
            QApplication.quit()

    def create_window(self, title, widget_class, *args):
        if title in self.windows and self.windows[title].isVisible():
            self.windows[title].raise_()
            return
        win = QMainWindow(self)
        win.setWindowTitle(f"⚡ {title}  —  STORM OS")
        win.setGeometry(160, 110, 960, 620)
        win.setStyleSheet(MAIN_STYLESHEET + "QMainWindow{background-color:#0A0A14;}")
        widget = widget_class(*args) if args else widget_class()
        win.setCentralWidget(widget)
        win.show()
        self.windows[title] = win
        self.status_bar.showMessage(f"⚡  Launched: {title}")

    def open_terminal(self):        self.create_window("Terminal",           Terminal,        self.fs)
    def open_file_manager(self):    self.create_window("File Manager",        FileManager,     self.fs)
    def open_process_manager(self): self.create_window("Process Manager",     ProcessManager)
    def open_memory_manager(self):  self.create_window("Memory Manager",      MemoryManager)
    def open_io_manager(self):      self.create_window("I/O Devices Manager", IOManager)
    def open_settings(self):        self.create_window("Settings",            Settings)


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    app.setFont(QFont("Segoe UI", 10))
    desktop = DesktopWindow()
    desktop.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
