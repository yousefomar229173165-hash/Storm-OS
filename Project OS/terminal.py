import os
from datetime import datetime
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                             QPlainTextEdit, QLineEdit, QPushButton, QLabel)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QTextCursor, QColor, QPainter, QLinearGradient, QPolygonF
from PyQt5.QtCore import QPointF

# ── ASCII STORM watermark (drawn as QPainter polygon tornado) ──────────────

class TornadoWatermark(QWidget):
    """Semi-transparent neon tornado drawn behind terminal text"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_TranslucentBackground)

    def paintEvent(self, event):
        import math
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        W, H = self.width(), self.height()
        cx, cy = W * 0.5, H * 0.44
        R = min(W, H) * 0.24

        # outer ring
        from PyQt5.QtGui import QPen, QBrush
        for w2, a2 in [(18, 6), (8, 12), (3, 22)]:
            pen = QPen(QColor(0, 200, 255, a2))
            pen.setWidth(w2)
            p.setPen(pen)
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(cx, cy), R * 1.52, R * 1.10)

        for w2, a2 in [(10, 5), (3, 12)]:
            pen = QPen(QColor(200, 0, 255, a2))
            pen.setWidth(w2)
            p.setPen(pen)
            p.drawEllipse(QPointF(cx, cy), R * 1.30, R * 0.95)

        # spiral
        for arm in range(4):
            base = math.radians(arm * 90)
            prev = None
            for i in range(70):
                t = i / 69.0
                r = R * t
                ang = base + t * math.pi * 4.0
                px = cx + r * math.cos(ang)
                py = cy + r * math.sin(ang) * 0.70 + R * t * 0.95
                if prev:
                    pen = QPen(QColor(0, 160, 220, int(18 * (1 - t * 0.6))))
                    pen.setWidthF(max(1.0, (1-t)*4.5))
                    p.setPen(pen)
                    p.drawLine(QPointF(*prev), QPointF(px, py))
                prev = (px, py)

        # STORM text watermark
        p.setPen(QPen(QColor(0, 180, 255, 18)))
        f = QFont("Segoe UI", int(R * 0.55), QFont.Bold)
        p.setFont(f)
        p.drawText(QPointF(cx - R * 0.85, cy + R * 1.72), "STORM")

        p.end()


# ══════════════════════════════════════════════════════════════════
#  TERMINAL WIDGET
# ══════════════════════════════════════════════════════════════════

STORM_BANNER = """\
╔══════════════════════════════════════════════════════════╗
║   ⚡  S T O R M   O S  —  Terminal  v1.0               ║
║      Cyber Security Team  |  Linux Shell Emulator       ║
╚══════════════════════════════════════════════════════════╝
Type  help  for the full command list.
"""


class Terminal(QWidget):

    def __init__(self, file_system):
        super().__init__()
        self.fs = file_system
        self.history = []          # command history
        self.hist_idx = -1
        self.users = {"user": "user123", "root": "toor"}
        self.current_user = "user"
        self.nano_mode = False     # simple nano editor state
        self.nano_file = ""
        self.nano_buf  = []
        self.init_ui()
        self._out(STORM_BANNER)

    # ── UI ────────────────────────────────────────────────────────

    def init_ui(self):
        lo = QVBoxLayout(self)
        lo.setContentsMargins(0, 0, 0, 0)
        lo.setSpacing(0)

        # title bar
        title_bar = QWidget()
        title_bar.setFixedHeight(36)
        title_bar.setStyleSheet(
            "background:rgba(3,8,22,230); border-bottom:1px solid rgba(0,180,255,60);")
        tbl = QHBoxLayout(title_bar)
        tbl.setContentsMargins(14, 0, 14, 0)

        lbl = QLabel("💻  STORM Terminal")
        lbl.setStyleSheet("color:#00C8FF; font-size:13px; font-weight:800; "
                          "letter-spacing:2px; background:transparent;")
        tbl.addWidget(lbl)

        self.path_lbl = QLabel()
        self.path_lbl.setStyleSheet("color:#1A7A9A; font-family:Consolas; "
                                    "font-size:11px; background:transparent;")
        tbl.addWidget(self.path_lbl)
        tbl.addStretch()

        clr = QPushButton("⊗ Clear")
        clr.setFixedSize(80, 26)
        clr.setStyleSheet("""
            QPushButton { background:rgba(0,60,100,120); border:1px solid rgba(0,180,255,60);
                          border-radius:5px; color:#5AC8E8; font-size:11px; }
            QPushButton:hover { background:rgba(0,100,160,180); color:#00C8FF; }
        """)
        clr.clicked.connect(self.clear_terminal)
        tbl.addWidget(clr)

        lo.addWidget(title_bar)

        # output area container (watermark behind text)
        out_container = QWidget()
        out_container.setStyleSheet("background:transparent;")
        ocl = QVBoxLayout(out_container)
        ocl.setContentsMargins(0, 0, 0, 0)

        # watermark (painted widget, behind)
        self.watermark = TornadoWatermark(out_container)
        self.watermark.setGeometry(0, 0, 900, 500)
        self.watermark.lower()

        # output text
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setStyleSheet("""
            QPlainTextEdit {
                background-color: rgba(2, 6, 18, 215);
                color: #00E5FF;
                border: none;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 15px;
                padding: 12px 16px;
                selection-background-color: rgba(0, 160, 220, 120);
            }
        """)
        self.output.setFont(QFont("Consolas", 15))
        ocl.addWidget(self.output)
        lo.addWidget(out_container, 1)

        # input area
        inp_w = QWidget()
        inp_w.setFixedHeight(44)
        inp_w.setStyleSheet(
            "background:rgba(2,6,18,230); border-top:1px solid rgba(0,180,255,55);")
        il = QHBoxLayout(inp_w)
        il.setContentsMargins(12, 6, 12, 6)
        il.setSpacing(6)

        self.prompt_lbl = QLabel()
        self.prompt_lbl.setStyleSheet(
            "color:#00FF88; font-family:Consolas; font-size:15px; "
            "font-weight:bold; background:transparent;")
        il.addWidget(self.prompt_lbl)

        self.cmd_input = QLineEdit()
        self.cmd_input.setStyleSheet("""
            QLineEdit {
                background: transparent;
                color: #E0F8FF;
                border: none;
                font-family: Consolas;
                font-size: 15px;
                padding: 2px;
                selection-background-color: rgba(0,160,220,140);
            }
        """)
        self.cmd_input.returnPressed.connect(self._exec)
        il.addWidget(self.cmd_input)

        lo.addWidget(inp_w)
        self._update_prompt()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, 'watermark'):
            self.watermark.setGeometry(0, 0, self.width(), self.height())

    # ── helpers ───────────────────────────────────────────────────

    def _out(self, text, color=None):
        self.output.appendPlainText(text)
        cur = self.output.textCursor()
        cur.movePosition(QTextCursor.End)
        self.output.setTextCursor(cur)

    def _update_prompt(self):
        path = self.fs.get_current_path()
        short = "~" if path == "/home/user" else path
        sym   = "#" if self.current_user == "root" else "$"
        col   = "#FF5555" if self.current_user == "root" else "#00FF88"
        self.prompt_lbl.setText(f"{self.current_user}@storm:{short}{sym} ")
        self.prompt_lbl.setStyleSheet(
            f"color:{col}; font-family:Consolas; font-size:15px; "
            "font-weight:bold; background:transparent;")
        self.path_lbl.setText(f"📂 {short}")

    # ── execute ───────────────────────────────────────────────────

    def _exec(self):
        raw = self.cmd_input.text().strip()
        self.cmd_input.clear()
        if not raw:
            return

        # nano mode: collect input until Ctrl+X (type :q or exit)
        if self.nano_mode:
            if raw.lower() in (":q", ":wq", "exit", "ctrl+x"):
                content = "\n".join(self.nano_buf)
                ok, msg = self.fs.write_file(self.nano_file, content)
                self._out(f"[nano] Saved '{self.nano_file}'" if ok else f"[nano] {msg}")
                self.nano_mode = False
                self.nano_buf  = []
                self.nano_file = ""
            else:
                self.nano_buf.append(raw)
                self._out(f"  {raw}")
            return

        self.history.insert(0, raw)
        self.hist_idx = -1

        prompt = self.prompt_lbl.text()
        self._out(f"{prompt}{raw}")

        parts = raw.split()
        cmd   = parts[0].lower()
        args  = parts[1:]
        flags = [a for a in args if a.startswith("-")]
        pargs = [a for a in args if not a.startswith("-")]

        dispatch = {
            "pwd":     self._pwd,
            "ls":      self._ls,
            "cd":      self._cd,
            "mkdir":   self._mkdir,
            "touch":   self._touch,
            "rm":      self._rm,
            "rmdir":   self._rmdir,
            "nano":    self._nano,
            "cat":     self._cat,
            "echo":    self._echo,
            "bash":    self._bash,
            "chmod":   self._chmod,
            "sudo":    self._sudo,
            "whoami":  self._whoami,
            "useradd": self._useradd,
            "passwd":  self._passwd,
            "userdel": self._userdel,
            "stat":    self._stat,
            "clear":   self.clear_terminal,
            "history": self._history_cmd,
            "exit":    self._exit_cmd,
            "su":      self._su,
            "ps":      self._ps,
            "df":      self._df,
            "free":    self._free_cmd,
            "date":    self._date,
            "neofetch":self._neofetch,
            "help":    self._help,
        }

        fn = dispatch.get(cmd)
        if fn:
            try:
                fn(flags, pargs)
            except Exception as e:
                self._out(f"Error: {e}")
        else:
            self._out(f"storm: command not found: {cmd}  (type 'help' for list)")

    # ── commands ──────────────────────────────────────────────────

    def _pwd(self, flags, args):
        self._out(self.fs.get_current_path())

    def _ls(self, flags, args):
        path  = args[0] if args else None
        items, err = self.fs.list_directory(path)
        if err:
            self._out(f"ls: {err}"); return
        if not items:
            return

        show_hidden = "-a" in flags
        long_fmt    = "-l" in flags

        if long_fmt:
            self._out(f"{'Type':<6} {'Size':>8}  {'Modified':<18} Name")
            self._out("-" * 52)
        for it in items:
            if it['name'].startswith('.') and not show_hidden:
                continue
            icon = "📁" if it['type'] == 'DIR' else "📄"
            if long_fmt:
                self._out(f"{it['type']:<6} {str(it['size']):>8}  {it['modified']:<18} {icon} {it['name']}")
            else:
                self._out(f"  {icon} {it['name']}")

    def _cd(self, flags, args):
        dest = args[0] if args else "/home/user"
        ok, err = self.fs.change_directory(dest)
        if not ok:
            self._out(f"cd: {err}")
        self._update_prompt()

    def _mkdir(self, flags, args):
        if not args:
            self._out("mkdir: missing operand"); return
        for name in args:
            if "-p" in flags:
                # create parents
                parts = name.strip("/").split("/")
                cur = "" if name.startswith("/") else self.fs.get_current_path()
                for part in parts:
                    path = f"{cur}/{part}" if cur not in ("/", "") else f"/{part}"
                    self.fs.create_directory(path)
                    cur = path
                self._out(f"mkdir: created '{name}'")
            else:
                ok, msg = self.fs.create_directory(name)
                self._out(msg)

    def _touch(self, flags, args):
        if not args:
            self._out("touch: missing operand"); return
        target = args[0]
        ref    = args[1] if len(args) > 1 else None

        node = self.fs.get_node(target)

        if "-c" in flags and not node:
            return   # don't create if -c and doesn't exist

        if not node:
            ok, msg = self.fs.create_file(target, "")
            self._out(msg); return

        now = datetime.now()
        if "-a" in flags:
            self._out(f"touch -a: updated access time of '{target}'  [{now.strftime('%H:%M:%S')}]")
        elif "-m" in flags:
            if hasattr(node, 'modified_at'):
                node.modified_at = now
            self._out(f"touch -m: updated modify time of '{target}'  [{now.strftime('%H:%M:%S')}]")
        elif "-d" in flags:
            ts = ref if ref else now.strftime("%Y-%m-%d")
            self._out(f"touch -d: set date of '{target}' to {ts}")
        elif "-r" in flags:
            if ref:
                ref_node = self.fs.get_node(ref)
                if ref_node and hasattr(ref_node, 'modified_at') and hasattr(node, 'modified_at'):
                    node.modified_at = ref_node.modified_at
                    self._out(f"touch -r: '{target}' timestamp copied from '{ref}'")
                else:
                    self._out(f"touch -r: '{ref}' not found")
            else:
                self._out("touch -r: need reference file")
        else:
            if hasattr(node, 'modified_at'):
                node.modified_at = now
            self._out(f"touch: updated '{target}'")

    def _rm(self, flags, args):
        if not args:
            self._out("rm: missing operand"); return
        for target in args:
            node = self.fs.get_node(target)
            if not node:
                self._out(f"rm: cannot remove '{target}': No such file or directory")
                continue
            if "-i" in flags:
                self._out(f"rm: remove '{target}'? (simulated: yes)")
            if "-r" in flags:
                self._out(f"rm -r: recursively removing '{target}'")
            ok, msg = self.fs.delete(target)
            if "-v" in flags or "-d" in flags:
                self._out(f"removed '{target}'" if ok else msg)
            elif not ok:
                self._out(f"rm: {msg}")
            elif ok and "-v" not in flags and "-d" not in flags:
                pass   # silent success like real rm

    def _rmdir(self, flags, args):
        if not args:
            self._out("rmdir: missing operand"); return
        for d in args:
            ok, msg = self.fs.delete(d)
            self._out(msg if not ok else f"rmdir: removed directory '{d}'")

    def _nano(self, flags, args):
        if not args:
            self._out("nano: missing filename"); return
        self.nano_file = args[0]
        node = self.fs.get_node(self.nano_file)
        existing = node.content if node and hasattr(node, 'content') else ""
        self.nano_buf = existing.split("\n") if existing else []
        self.nano_mode = True
        self._out(f"┌─────────────── nano: {self.nano_file} ───────────────┐")
        self._out("│  Type lines and press Enter. Type ':q' to save+exit  │")
        self._out("└─────────────────────────────────────────────────────┘")
        if existing:
            for ln in self.nano_buf:
                self._out(f"  {ln}")

    def _cat(self, flags, args):
        if not args:
            self._out("cat: missing operand"); return
        for f in args:
            content, err = self.fs.read_file(f)
            if err:
                self._out(f"cat: {f}: {err}"); continue
            lines = content.split("\n")
            if "-s" in flags:   # squeeze blank
                out, prev_blank = [], False
                for ln in lines:
                    if ln.strip() == "":
                        if not prev_blank: out.append(ln)
                        prev_blank = True
                    else:
                        out.append(ln); prev_blank = False
                lines = out
            for i, ln in enumerate(lines, 1):
                prefix = f"{i:4}  " if "-n" in flags else ""
                self._out(f"{prefix}{ln}")

    def _echo(self, flags, args):
        self._out(" ".join(args))

    def _bash(self, flags, args):
        self._out("bash: spawning subshell (simulated)")
        self._out("$ bash 5.1.16(1)-release  |  STORM OS")

    def _chmod(self, flags, args):
        if len(args) < 2:
            self._out("chmod: missing operands\nUsage: chmod [mode] [file]"); return
        mode, target = args[0], args[1]
        recursive = "-R" in flags
        node = self.fs.get_node(target)
        if not node:
            self._out(f"chmod: cannot access '{target}': No such file or directory"); return
        tag = " (recursive)" if recursive else ""
        self._out(f"chmod: mode {mode} applied to '{target}'{tag}")

    def _sudo(self, flags, args):
        if not args:
            self._out("sudo: missing command"); return
        sub_cmd = args[0].lower()
        self._out(f"[sudo] password for {self.current_user}: ••••••••  (simulated)")
        self._out(f"sudo: running '{' '.join(args)}' as root")
        # delegate
        sub_flags = [a for a in args[1:] if a.startswith("-")]
        sub_args  = [a for a in args[1:] if not a.startswith("-")]
        fn_map = {"ls": self._ls, "rm": self._rm, "mkdir": self._mkdir,
                  "chmod": self._chmod, "cat": self._cat}
        fn = fn_map.get(sub_cmd)
        if fn:
            fn(sub_flags, sub_args)

    def _whoami(self, flags, args):
        self._out(self.current_user)

    def _useradd(self, flags, args):
        if not args:
            self._out("useradd: missing username"); return
        uname = args[0]
        if uname in self.users:
            self._out(f"useradd: user '{uname}' already exists"); return
        self.users[uname] = ""
        if "-m" in flags:
            self.fs.create_directory(f"/home/{uname}")
            self._out(f"useradd: created user '{uname}' with home /home/{uname}")
        else:
            self._out(f"useradd: created user '{uname}'")

    def _passwd(self, flags, args):
        uname = args[0] if args else self.current_user
        if uname not in self.users:
            self._out(f"passwd: user '{uname}' does not exist"); return
        self._out(f"Changing password for {uname}.")
        self._out("New password:    ••••••••  (simulated)")
        self._out("Retype new password:  ••••••••")
        self.users[uname] = "newpass"
        self._out("passwd: password updated successfully")

    def _userdel(self, flags, args):
        if not args:
            self._out("userdel: missing username"); return
        uname = args[0]
        if uname == "user":
            self._out("userdel: cannot delete primary user"); return
        if uname not in self.users:
            self._out(f"userdel: user '{uname}' does not exist"); return
        del self.users[uname]
        self._out(f"userdel: user '{uname}' deleted")

    def _stat(self, flags, args):
        if not args:
            self._out("stat: missing operand"); return
        node = self.fs.get_node(args[0])
        if not node:
            self._out(f"stat: cannot stat '{args[0]}': No such file or directory"); return
        kind = "directory" if getattr(node, 'is_directory', False) else "regular file"
        size = getattr(node, 'size', 0)
        mod  = getattr(node, 'modified_at', datetime.now()).strftime("%Y-%m-%d %H:%M:%S")
        cre  = getattr(node, 'created_at',  datetime.now()).strftime("%Y-%m-%d %H:%M:%S")
        self._out(f"  File: {args[0]}")
        self._out(f"  Size: {size}          Type: {kind}")
        self._out(f"  Modified:  {mod}")
        self._out(f"  Created:   {cre}")
        self._out(f"  Owner: {self.current_user}  Permissions: -rwxr--r--")

    def _history_cmd(self, flags, args):
        if not self.history:
            self._out("(no history)"); return
        for i, cmd in enumerate(reversed(self.history), 1):
            self._out(f"  {i:3}  {cmd}")

    def _exit_cmd(self, flags, args):
        self._out("logout")
        import sys as _sys
        _sys.exit(0)

    def _su(self, flags, args):
        uname = args[0] if args else "root"
        if uname not in self.users:
            self._out(f"su: user '{uname}' does not exist"); return
        self._out(f"Password: ••••••••  (simulated)")
        self.current_user = uname
        self._update_prompt()
        self._out(f"Switched to user: {uname}")

    def _ps(self, flags, args):
        self._out("  PID  TTY          TIME  CMD")
        for pid, name in [(1,"systemd"),(42,"terminal"),(43,"file_manager"),
                          (44,"desktop_gui"),(45,"bash"),(67,"ps")]:
            self._out(f"  {pid:<5} pts/0   00:00:0{pid%9}  {name}")

    def _df(self, flags, args):
        self._out("Filesystem       Size   Used  Avail  Use%  Mounted on")
        self._out("storm_fs          256G    50G   206G   20%  /")
        self._out("tmpfs               8G     0G     8G    0%  /dev/shm")

    def _free_cmd(self, flags, args):
        self._out("               total       used       free     shared    available")
        self._out("Mem:            8192       1024       5120        128         6912")
        self._out("Swap:           2048          0       2048")

    def _date(self, flags, args):
        self._out(datetime.now().strftime("%A, %B %d, %Y  %I:%M:%S %p"))

    def _neofetch(self, flags, args):
        self._out(r"""
         .:::::::.          storm@os-simulator
        :::::::::::         ──────────────────
       ::: STORM  :::       OS:     STORM OS v1.0
        :::::::::::         Kernel: Simulated Linux 5.15
         '::::::::'         Shell:  storm-bash 1.0
          :::::::           DE:     STORM Desktop
         :::::::            WM:     Qt5 Window Manager
        :::::::             Theme:  Cyber Neon Dark
       :::::::              CPU:    Simulated x86_64 @ 2.4GHz
        :::::::             RAM:    1024 MB / 8192 MB
         :::::::            Disk:   50G / 256G (20%)
          ':::::'
""")

    def _help(self, flags, args):
        self._out("""
 ╔═══════════════════════════════════════════════════════════╗
 ║            STORM OS  —  Available Commands               ║
 ╠════════════════╦══════════════════════════════════════════╣
 ║  pwd           ║  Print working directory                 ║
 ║  ls            ║  List directory contents                 ║
 ║  ls -a         ║  Include hidden files                    ║
 ║  ls -l         ║  Long listing format                     ║
 ║  cd [dir]      ║  Change directory                        ║
 ║  mkdir <dir>   ║  Create directory                        ║
 ║  mkdir -p      ║  Create with parents                     ║
 ║  touch <file>  ║  Create / update file                    ║
 ║  touch -a      ║  Update access time                      ║
 ║  touch -m      ║  Update modify time                      ║
 ║  touch -c      ║  Don't create if not exists              ║
 ║  touch -d      ║  Set specific date                       ║
 ║  touch -r      ║  Copy timestamp from ref file            ║
 ║  rm <file>     ║  Remove file                             ║
 ║  rm -i         ║  Interactive remove                      ║
 ║  rm -v         ║  Verbose remove                          ║
 ║  rm -r         ║  Recursive remove                        ║
 ║  rm -d         ║  Remove directory                        ║
 ║  rmdir <dir>   ║  Remove empty directory                  ║
 ║  nano <file>   ║  Edit file (type :q to save+exit)        ║
 ║  cat <file>    ║  Display file contents                   ║
 ║  cat -n        ║  With line numbers                       ║
 ║  cat -s        ║  Squeeze blank lines                     ║
 ║  echo <text>   ║  Print text                              ║
 ║  bash          ║  Launch subshell                         ║
 ║  chmod         ║  Change permissions                      ║
 ║  chmod -R      ║  Recursive chmod                         ║
 ║  sudo <cmd>    ║  Run as root                             ║
 ║  whoami        ║  Print current user                      ║
 ║  useradd       ║  Add user                                ║
 ║  useradd -m    ║  Add user + home dir                     ║
 ║  passwd        ║  Change password                         ║
 ║  userdel       ║  Delete user                             ║
 ║  stat <file>   ║  File statistics                         ║
 ║  clear         ║  Clear terminal                          ║
 ║  history       ║  Command history                         ║
 ║  exit          ║  Exit terminal                           ║
 ║  su [user]     ║  Switch user                             ║
 ║  ps            ║  Show processes                          ║
 ║  df            ║  Disk usage                              ║
 ║  free          ║  Memory info                             ║
 ║  date          ║  Current date/time                       ║
 ║  neofetch      ║  System info                             ║
 ╚════════════════╩══════════════════════════════════════════╝
""")

    def clear_terminal(self, *_):
        self.output.clear()
