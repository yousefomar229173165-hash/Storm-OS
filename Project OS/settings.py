from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QGroupBox, QSlider, QScrollArea,
                             QFrame, QGridLayout, QGraphicsDropShadowEffect,
                             QMessageBox)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QColor, QFont


# ── reusable neon card ────────────────────────────────────────
class Card(QGroupBox):
    def __init__(self, title, parent=None):
        super().__init__(title, parent)
        self.setStyleSheet("""
            QGroupBox {
                background-color: rgba(8, 12, 35, 210);
                border: 1px solid rgba(0, 180, 255, 55);
                border-radius: 12px;
                margin-top: 14px;
                padding: 10px;
                color: #00CFFF;
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1.5px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 6px;
                color: #00CFFF;
            }
        """)


# ── neon slider ───────────────────────────────────────────────
SLIDER_STYLE = """
    QSlider::groove:horizontal {
        height: 4px;
        background: rgba(0, 100, 160, 80);
        border-radius: 2px;
    }
    QSlider::sub-page:horizontal {
        background: qlineargradient(x1:0,y1:0,x2:1,y2:0,
            stop:0 #004488, stop:1 #00CCFF);
        border-radius: 2px;
    }
    QSlider::handle:horizontal {
        background: #00DDFF;
        border: 2px solid #00AADD;
        width: 14px;
        height: 14px;
        margin: -5px 0;
        border-radius: 7px;
    }
    QSlider::handle:horizontal:hover {
        background: #FFFFFF;
        border: 2px solid #00EEFF;
    }
"""


def neon_label(text, size=12, color="#A0D8EF", bold=False):
    lbl = QLabel(text)
    w = "700" if bold else "400"
    lbl.setStyleSheet(
        f"color:{color}; font-size:{size}px; font-weight:{w}; background:transparent;"
    )
    return lbl


# ─────────────────────────────────────────────────────────────
class Settings(QWidget):
    def __init__(self, open_terminal=None, open_file_manager=None,
                 open_process_manager=None, open_memory_manager=None,
                 open_io_manager=None):
        super().__init__()
        # optional callbacks to launch other apps
        self._launchers = {
            "💻 Terminal":        open_terminal,
            "📁 File Manager":    open_file_manager,
            "⚙️ Processes":       open_process_manager,
            "🧠 Memory":          open_memory_manager,
            "🔌 I/O Devices":     open_io_manager,
        }
        # state
        self.brightness = 75
        self.volume     = 60
        self.net_tick   = 0
        self.init_ui()

        self.net_timer = QTimer()
        self.net_timer.timeout.connect(self._update_network)
        self.net_timer.start(1800)

    # ── main layout ──────────────────────────────────────────
    def init_ui(self):
        self.setStyleSheet("""
            QWidget { background-color: #03040E; color: #C0E8FF; }
            QScrollArea { background: transparent; border: none; }
            QLabel { background: transparent; }
        """)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background: transparent; border: none;")

        inner = QWidget()
        inner.setStyleSheet("background: transparent;")
        vbox = QVBoxLayout(inner)
        vbox.setContentsMargins(22, 18, 22, 22)
        vbox.setSpacing(16)

        # title
        title = QLabel("⚙️  STORM OS  —  Settings")
        title.setStyleSheet(
            "color:#00DEFF; font-size:20px; font-weight:800;"
            "letter-spacing:4px; background:transparent; margin-bottom:4px;"
        )
        vbox.addWidget(title)

        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet("background: rgba(0,180,255,55); border:none;")
        vbox.addWidget(line)

        vbox.addWidget(self._build_brightness())
        vbox.addWidget(self._build_volume())
        vbox.addWidget(self._build_network())
        vbox.addWidget(self._build_launcher())
        vbox.addWidget(self._build_system_info())
        vbox.addStretch()

        scroll.setWidget(inner)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.addWidget(scroll)

    # ── BRIGHTNESS ───────────────────────────────────────────
    def _build_brightness(self):
        card = Card("☀  BRIGHTNESS")
        lay  = QVBoxLayout(card)
        lay.setSpacing(10)

        row = QHBoxLayout()
        self.bright_icon = neon_label("🌑", 22)
        self.bright_val  = neon_label(f"{self.brightness}%", 14, "#00EEFF", bold=True)
        self.bright_val.setFixedWidth(48)
        self.bright_val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        self.bright_slider = QSlider(Qt.Horizontal)
        self.bright_slider.setRange(0, 100)
        self.bright_slider.setValue(self.brightness)
        self.bright_slider.setStyleSheet(SLIDER_STYLE)
        self.bright_slider.valueChanged.connect(self._on_brightness)

        row.addWidget(self.bright_icon)
        row.addWidget(self.bright_slider, 1)
        row.addWidget(self.bright_val)
        lay.addLayout(row)

        # quick preset buttons
        btn_row = QHBoxLayout()
        for label, val in [("🌑  10%", 10), ("🌓  50%", 50), ("🌕  75%", 75), ("☀  100%", 100)]:
            b = self._preset_btn(label)
            b.clicked.connect(lambda _, v=val: self.bright_slider.setValue(v))
            btn_row.addWidget(b)
        lay.addLayout(btn_row)
        return card

    def _on_brightness(self, v):
        self.brightness = v
        self.bright_val.setText(f"{v}%")
        icons = ["🌑","🌑","🌒","🌓","🌔","🌕","☀","☀"]
        self.bright_icon.setText(icons[min(v * 7 // 100, 7)])

    # ── VOLUME ───────────────────────────────────────────────
    def _build_volume(self):
        card = Card("🔊  SOUND & VOLUME")
        lay  = QVBoxLayout(card)
        lay.setSpacing(10)

        row = QHBoxLayout()
        self.vol_icon = neon_label("🔇", 22)
        self.vol_val  = neon_label(f"{self.volume}%", 14, "#00EEFF", bold=True)
        self.vol_val.setFixedWidth(48)
        self.vol_val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        self.vol_slider = QSlider(Qt.Horizontal)
        self.vol_slider.setRange(0, 100)
        self.vol_slider.setValue(self.volume)
        self.vol_slider.setStyleSheet(SLIDER_STYLE)
        self.vol_slider.valueChanged.connect(self._on_volume)

        row.addWidget(self.vol_icon)
        row.addWidget(self.vol_slider, 1)
        row.addWidget(self.vol_val)
        lay.addLayout(row)

        btn_row = QHBoxLayout()
        for label, val in [("🔇  Mute", 0), ("🔉  25%", 25), ("🔊  60%", 60), ("📢  100%", 100)]:
            b = self._preset_btn(label)
            b.clicked.connect(lambda _, v=val: self.vol_slider.setValue(v))
            btn_row.addWidget(b)
        lay.addLayout(btn_row)
        return card

    def _on_volume(self, v):
        self.volume = v
        self.vol_val.setText(f"{v}%")
        if v == 0:      icon = "🔇"
        elif v < 40:    icon = "🔈"
        elif v < 75:    icon = "🔉"
        else:           icon = "🔊"
        self.vol_icon.setText(icon)

    # ── NETWORK ──────────────────────────────────────────────
    def _build_network(self):
        card = Card("📶  NETWORK")
        lay  = QVBoxLayout(card)
        lay.setSpacing(10)

        # status row
        status_row = QHBoxLayout()
        self.net_dot   = neon_label("●", 18, "#00FF88")
        self.net_name  = neon_label("STORM-WiFi-5G", 12, "#A0D8EF", bold=True)
        self.net_speed = neon_label("↑ 12 Mbps   ↓ 48 Mbps", 11, "#6AB0CC")
        status_row.addWidget(self.net_dot)
        status_row.addWidget(self.net_name)
        status_row.addStretch()
        status_row.addWidget(self.net_speed)
        lay.addLayout(status_row)

        # signal bars
        bars_row = QHBoxLayout()
        bars_row.addWidget(neon_label("Signal:", 11))
        self.bar_labels = []
        for i in range(5):
            b = neon_label("▐", 18, "#00CCFF" if i < 4 else "#223344")
            self.bar_labels.append(b)
            bars_row.addWidget(b)
        bars_row.addStretch()

        self.ping_lbl = neon_label("Ping: 14 ms", 11, "#6AB0CC")
        bars_row.addWidget(self.ping_lbl)
        lay.addLayout(bars_row)

        # interfaces
        grid = QGridLayout()
        grid.setSpacing(8)
        for row_i, (iface, addr, state, col) in enumerate([
            ("eth0",   "192.168.1.101", "Connected",    "#00FF88"),
            ("wlan0",  "192.168.1.102", "Connected",    "#00FF88"),
            ("lo",     "127.0.0.1",     "Loopback",     "#6688AA"),
            ("vpn0",   "10.8.0.2",      "Disconnected", "#FF5555"),
        ]):
            grid.addWidget(neon_label(iface, 11, "#00CCFF", bold=True), row_i, 0)
            grid.addWidget(neon_label(addr,  11, "#8BBCCC"),              row_i, 1)
            grid.addWidget(neon_label(state, 11, col),                    row_i, 2)
        lay.addLayout(grid)

        toggle_row = QHBoxLayout()
        self.wifi_btn = self._action_btn("📶  WiFi ON", "#004488", "#00AAFF")
        self.wifi_btn.clicked.connect(self._toggle_wifi)
        toggle_row.addWidget(self.wifi_btn)

        self.vpn_btn = self._action_btn("🔒  Connect VPN", "#330044", "#AA44FF")
        self.vpn_btn.clicked.connect(self._toggle_vpn)
        toggle_row.addWidget(self.vpn_btn)
        toggle_row.addStretch()
        lay.addLayout(toggle_row)

        self._wifi_on = True
        self._vpn_on  = False
        return card

    def _update_network(self):
        import random
        self.net_tick += 1
        up   = random.randint(8,  25)
        down = random.randint(30, 90)
        ping = random.randint(8,  35)
        self.net_speed.setText(f"↑ {up} Mbps   ↓ {down} Mbps")
        self.ping_lbl.setText(f"Ping: {ping} ms")
        # animate bars
        bars = random.randint(3, 5) if self._wifi_on else 0
        colors = ["#00CCFF", "#00CCFF", "#00CCFF", "#00CCFF", "#00CCFF"]
        for i, b in enumerate(self.bar_labels):
            b.setStyleSheet(
                f"color:{'#00CCFF' if i < bars else '#1A2A3A'};"
                "background:transparent; font-size:18px;"
            )

    def _toggle_wifi(self):
        self._wifi_on = not self._wifi_on
        if self._wifi_on:
            self.wifi_btn.setText("📶  WiFi ON")
            self.net_dot.setStyleSheet("color:#00FF88; background:transparent; font-size:18px;")
        else:
            self.wifi_btn.setText("📵  WiFi OFF")
            self.net_dot.setStyleSheet("color:#FF5555; background:transparent; font-size:18px;")

    def _toggle_vpn(self):
        self._vpn_on = not self._vpn_on
        self.vpn_btn.setText("🔓  Disconnect VPN" if self._vpn_on else "🔒  Connect VPN")

    # ── APP LAUNCHER ─────────────────────────────────────────
    def _build_launcher(self):
        card = Card("🚀  LAUNCH APPLICATION")
        grid = QGridLayout(card)
        grid.setSpacing(10)

        apps = [
            ("💻", "Terminal",    self._launchers.get("💻 Terminal")),
            ("📁", "File Manager",self._launchers.get("📁 File Manager")),
            ("⚙️", "Processes",   self._launchers.get("⚙️ Processes")),
            ("🧠", "Memory",      self._launchers.get("🧠 Memory")),
            ("🔌", "I/O Devices", self._launchers.get("🔌 I/O Devices")),
            ("🔧", "Settings",    None),
        ]

        for i, (icon, name, fn) in enumerate(apps):
            btn = QPushButton(f"{icon}\n{name}")
            btn.setFixedSize(110, 70)
            btn.setStyleSheet("""
                QPushButton {
                    background: rgba(0, 25, 65, 180);
                    border: 1px solid rgba(0, 150, 210, 70);
                    border-radius: 12px;
                    color: #90CDE8;
                    font-size: 12px;
                    font-weight: 600;
                    padding: 4px;
                }
                QPushButton:hover {
                    background: rgba(0, 70, 155, 210);
                    border: 1px solid rgba(0, 210, 255, 200);
                    color: #FFFFFF;
                }
                QPushButton:pressed {
                    background: rgba(0, 40, 110, 240);
                    border: 1px solid #00E5FF;
                }
            """)
            sh = QGraphicsDropShadowEffect()
            sh.setBlurRadius(14)
            sh.setColor(QColor(0, 170, 255, 55))
            sh.setOffset(0, 3)
            btn.setGraphicsEffect(sh)
            if fn:
                btn.clicked.connect(fn)
            else:
                btn.setEnabled(False)
                btn.setStyleSheet(btn.styleSheet() +
                    "QPushButton:disabled{opacity:0.5; color:#334455;}")
            grid.addWidget(btn, i // 3, i % 3)

        return card

    # ── SYSTEM INFO ──────────────────────────────────────────
    def _build_system_info(self):
        card = Card("💻  SYSTEM INFORMATION")
        lay  = QVBoxLayout(card)
        lay.setSpacing(6)

        rows = [
            ("OS",          "STORM OS  v1.0"),
            ("Kernel",      "storm-kernel 5.15.0"),
            ("Framework",   "Python 3.x  +  PyQt5"),
            ("Architecture","Simulated OS Environment"),
            ("Theme",       "STORM Dark — Neon Cyan"),
            ("Features",    "Terminal · Files · Procs · Memory · I/O"),
        ]
        for k, v in rows:
            row = QHBoxLayout()
            row.addWidget(neon_label(f"{k}:", 11, "#00AACC", bold=True))
            row.addWidget(neon_label(v, 11, "#7ABACC"))
            row.addStretch()
            lay.addLayout(row)

        sep = QFrame()
        sep.setFixedHeight(1)
        sep.setStyleSheet("background:rgba(0,150,200,40); border:none; margin:4px 0;")
        lay.addWidget(sep)

        btn_row = QHBoxLayout()
        for label, fn in [
            ("📖 About",   self._show_about),
            ("👥 Credits", self._show_credits),
            ("❓ Help",    self._show_help),
        ]:
            b = self._action_btn(label, "#001830", "#0088BB")
            b.clicked.connect(fn)
            btn_row.addWidget(b)
        btn_row.addStretch()
        lay.addLayout(btn_row)
        return card

    # ── helpers ──────────────────────────────────────────────
    def _preset_btn(self, text):
        b = QPushButton(text)
        b.setFixedHeight(28)
        b.setStyleSheet("""
            QPushButton {
                background: rgba(0, 30, 70, 160);
                border: 1px solid rgba(0, 130, 190, 65);
                border-radius: 7px;
                color: #80C8E0;
                font-size: 10px;
                padding: 0 8px;
            }
            QPushButton:hover {
                background: rgba(0, 70, 150, 200);
                border: 1px solid rgba(0, 200, 255, 180);
                color: #fff;
            }
        """)
        return b

    def _action_btn(self, text, bg, border):
        b = QPushButton(text)
        b.setFixedHeight(32)
        b.setStyleSheet(f"""
            QPushButton {{
                background: {bg};
                border: 1px solid {border};
                border-radius: 8px;
                color: #90CCE8;
                font-size: 11px;
                font-weight: 600;
                padding: 0 14px;
            }}
            QPushButton:hover {{
                background: rgba(0, 90, 170, 210);
                border: 1px solid #00DDFF;
                color: #fff;
            }}
        """)
        return b

    # ── dialogs ──────────────────────────────────────────────
    def _dialog(self, title, html):
        d = QMessageBox(self)
        d.setWindowTitle(title)
        d.setText(html)
        d.setStyleSheet("""
            QMessageBox { background-color: #03040E; }
            QLabel { color: #C0E8FF; background: transparent; font-size: 12px; }
            QPushButton {
                background: #001830; border: 1px solid rgba(0,150,210,80);
                border-radius: 7px; color: #80C8E8;
                padding: 5px 18px; font-size: 12px;
            }
            QPushButton:hover { background: rgba(0,80,160,200); color: #fff; }
        """)
        d.exec_()

    def _show_about(self):
        self._dialog("About STORM OS", """
            <h2 style='color:#00DEFF;'>⚡ STORM OS v1.0</h2>
            <p style='color:#8BBCCC;'>A visual OS simulation built with Python + PyQt5.</p>
            <p style='color:#8BBCCC;'><b style='color:#00AACC;'>Features:</b><br>
            Terminal · File Manager · Process Manager<br>
            Memory Manager · I/O Devices · Animated Storm UI</p>
        """)

    def _show_credits(self):
        self._dialog("Credits", """
            <h2 style='color:#00DEFF;'>👥 Credits</h2>
            <p style='color:#8BBCCC;'><b style='color:#00AACC;'>Project:</b> STORM OS Simulator</p>
            <p style='color:#8BBCCC;'><b style='color:#00AACC;'>Stack:</b> Python 3.x · PyQt5 · Custom Rendering</p>
            <p style='color:#8BBCCC;'><b style='color:#00AACC;'>Design:</b> STORM Dark Neon Theme</p>
        """)

    def _show_help(self):
        self._dialog("Help", """
            <h2 style='color:#00DEFF;'>❓ How to Use</h2>
            <p style='color:#8BBCCC;'>
            <b style='color:#00AACC;'>Brightness:</b> Drag slider or tap preset buttons<br>
            <b style='color:#00AACC;'>Volume:</b> Drag slider or tap preset buttons<br>
            <b style='color:#00AACC;'>Network:</b> Toggle WiFi / VPN buttons<br>
            <b style='color:#00AACC;'>Launcher:</b> Click any app icon to open it<br>
            <b style='color:#00AACC;'>Terminal:</b> ls, cd, mkdir, touch, cat, clear
            </p>
        """)
