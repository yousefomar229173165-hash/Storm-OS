# STORM OS - Color scheme and styling

COLORS = {
    'background':    '#0A0A14',
    'surface':       '#10101E',
    'surface2':      '#16162A',
    'sidebar':       '#0D0D1E',
    'terminal_bg':   '#080810',
    'terminal_fg':   '#E0D0FF',
    'button':        '#1A1A30',
    'button_hover':  '#25253D',
    'accent':        '#7C3AED',
    'accent_bright': '#A855F7',
    'accent_glow':   '#6D28D9',
    'success':       '#10B981',
    'warning':       '#F59E0B',
    'error':         '#EF4444',
    'text_primary':  '#F0E6FF',
    'text_secondary':'#9CA3AF',
    'border':        '#2D1B5E',
    'border_bright': '#5B21B6',
    'highlight':     '#7C3AED',
}

MAIN_STYLESHEET = """
QMainWindow {
    background-color: #0A0A14;
}

QWidget {
    color: #F0E6FF;
    font-family: 'Segoe UI', 'Consolas', sans-serif;
    background-color: transparent;
}

QPushButton {
    background-color: #1A1A30;
    border: 1px solid #2D1B5E;
    border-radius: 6px;
    padding: 8px 16px;
    color: #D8B4FE;
    font-size: 12px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #25253D;
    border: 1px solid #7C3AED;
    color: #F0E6FF;
}

QPushButton:pressed {
    background-color: #7C3AED;
    border: 1px solid #A855F7;
    color: #FFFFFF;
}

QLabel {
    color: #F0E6FF;
    background-color: transparent;
}

QLineEdit {
    background-color: #10101E;
    border: 1px solid #2D1B5E;
    border-radius: 5px;
    padding: 6px 10px;
    color: #F0E6FF;
    font-family: 'Consolas', monospace;
    selection-background-color: #7C3AED;
}

QLineEdit:focus {
    border: 1px solid #7C3AED;
}

QTextEdit, QPlainTextEdit {
    background-color: #080810;
    color: #D8B4FE;
    border: 1px solid #2D1B5E;
    border-radius: 5px;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 13px;
    padding: 8px;
    selection-background-color: #5B21B6;
}

QTreeWidget, QTableWidget {
    background-color: #10101E;
    color: #F0E6FF;
    border: 1px solid #2D1B5E;
    alternate-background-color: #131320;
    gridline-color: #1D1D35;
    border-radius: 5px;
}

QTreeWidget::item:hover, QTableWidget::item:hover {
    background-color: #1D1D35;
}

QTreeWidget::item:selected, QTableWidget::item:selected {
    background-color: #5B21B6;
    color: #FFFFFF;
}

QHeaderView::section {
    background-color: #0D0D1E;
    color: #9CA3AF;
    padding: 6px;
    border: none;
    border-bottom: 1px solid #2D1B5E;
    font-weight: 600;
    font-size: 11px;
    text-transform: uppercase;
}

QScrollBar:vertical {
    background: #0A0A14;
    width: 8px;
    border-radius: 4px;
}

QScrollBar::handle:vertical {
    background: #2D1B5E;
    border-radius: 4px;
    min-height: 20px;
}

QScrollBar::handle:vertical:hover {
    background: #7C3AED;
}

QScrollBar:horizontal {
    background: #0A0A14;
    height: 8px;
    border-radius: 4px;
}

QScrollBar::handle:horizontal {
    background: #2D1B5E;
    border-radius: 4px;
    min-width: 20px;
}

QScrollBar::handle:horizontal:hover {
    background: #7C3AED;
}

QMenuBar {
    background-color: #0D0D1E;
    color: #F0E6FF;
    border-bottom: 1px solid #2D1B5E;
}

QMenuBar::item:selected {
    background-color: #1A1A30;
}

QMenu {
    background-color: #10101E;
    color: #F0E6FF;
    border: 1px solid #2D1B5E;
    border-radius: 6px;
    padding: 4px;
}

QMenu::item:selected {
    background-color: #5B21B6;
    border-radius: 4px;
}

QStatusBar {
    background-color: #0D0D1E;
    color: #6B7280;
    border-top: 1px solid #2D1B5E;
    font-size: 11px;
}

QProgressBar {
    border: 1px solid #2D1B5E;
    border-radius: 5px;
    text-align: center;
    background-color: #10101E;
    height: 20px;
    color: #F0E6FF;
    font-size: 11px;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 #5B21B6, stop:1 #A855F7);
    border-radius: 4px;
}

QGroupBox {
    border: 1px solid #2D1B5E;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 12px;
    background-color: #0D0D1E;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    color: #7C3AED;
    font-weight: 600;
    font-size: 11px;
    text-transform: uppercase;
}

QSplitter::handle {
    background-color: #2D1B5E;
}

QSplitter::handle:hover {
    background-color: #7C3AED;
}

QTabWidget::pane {
    border: 1px solid #2D1B5E;
    background-color: #0D0D1E;
}

QTabBar::tab {
    background-color: #10101E;
    color: #9CA3AF;
    padding: 8px 16px;
    border: 1px solid #2D1B5E;
    border-bottom: none;
}

QTabBar::tab:selected {
    background-color: #1A1A30;
    color: #A855F7;
    border-bottom: 2px solid #7C3AED;
}

QDialog {
    background-color: #0A0A14;
}

QMessageBox {
    background-color: #10101E;
}

QInputDialog {
    background-color: #10101E;
}
"""
