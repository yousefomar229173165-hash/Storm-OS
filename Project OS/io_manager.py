from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QGroupBox, QTableWidget,
                             QTableWidgetItem, QHeaderView, QTextEdit,
                             QMessageBox)
from PyQt5.QtCore import Qt, QTimer
from datetime import datetime
import random

class IODevice:
    """Represents an I/O device"""
    def __init__(self, name, device_type, status="Connected"):
        self.name = name
        self.device_type = device_type
        self.status = status
        self.connected_at = datetime.now()
        self.data_transferred = 0
        self.speed = random.randint(1, 100)  # MB/s

class IOManager(QWidget):
    """I/O devices management"""
    def __init__(self):
        super().__init__()
        self.devices = []
        self.event_log = []
        self.init_ui()
        self.create_default_devices()
        self.refresh_view()
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.simulate_io_activity)
        self.timer.start(2000)
    
    def init_ui(self):
        """Initialize I/O manager UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Title
        title_label = QLabel("🔌 I/O Devices Manager")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title_label)
        
        # Devices group
        devices_group = QGroupBox("Connected Devices")
        devices_layout = QVBoxLayout()
        
        self.device_table = QTableWidget()
        self.device_table.setColumnCount(5)
        self.device_table.setHorizontalHeaderLabels([
            "Device Name", "Type", "Status", "Speed (MB/s)", "Data Transferred"
        ])
        self.device_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.device_table.setAlternatingRowColors(True)
        self.device_table.setSelectionBehavior(QTableWidget.SelectRows)
        devices_layout.addWidget(self.device_table)
        
        devices_group.setLayout(devices_layout)
        layout.addWidget(devices_group)
        
        # Device controls
        controls_group = QGroupBox("Device Controls")
        controls_layout = QHBoxLayout()
        
        self.connect_btn = QPushButton("🔌 Connect Device")
        self.connect_btn.clicked.connect(self.connect_device)
        self.connect_btn.setStyleSheet("background-color: #4CAF50; font-weight: bold;")
        controls_layout.addWidget(self.connect_btn)
        
        self.disconnect_btn = QPushButton("🔒 Disconnect Device")
        self.disconnect_btn.clicked.connect(self.disconnect_device)
        self.disconnect_btn.setStyleSheet("background-color: #F44336; font-weight: bold;")
        controls_layout.addWidget(self.disconnect_btn)
        
        self.refresh_io_btn = QPushButton("🔄 Refresh")
        self.refresh_io_btn.clicked.connect(self.refresh_view)
        controls_layout.addWidget(self.refresh_io_btn)
        
        self.reset_io_btn = QPushButton("🔃 Reset Stats")
        self.reset_io_btn.clicked.connect(self.reset_stats)
        controls_layout.addWidget(self.reset_io_btn)
        
        controls_group.setLayout(controls_layout)
        layout.addWidget(controls_group)
        
        # Event log
        log_group = QGroupBox("I/O Event Log")
        log_layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(200)
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #1E1E1E;
                color: #4CAF50;
                border: 1px solid #404040;
                font-family: 'Consolas';
                font-size: 12px;
            }
        """)
        log_layout.addWidget(self.log_text)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)
        
        # Statistics
        stats_group = QGroupBox("I/O Statistics")
        stats_layout = QHBoxLayout()
        
        self.total_devices_label = QLabel("Total Devices: 0")
        self.total_devices_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #0078D4;")
        stats_layout.addWidget(self.total_devices_label)
        
        self.connected_label = QLabel("Connected: 0")
        self.connected_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #4CAF50;")
        stats_layout.addWidget(self.connected_label)
        
        self.disconnected_label = QLabel("Disconnected: 0")
        self.disconnected_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #F44336;")
        stats_layout.addWidget(self.disconnected_label)
        
        stats_layout.addStretch()
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        self.setLayout(layout)
    
    def create_default_devices(self):
        """Create default I/O devices"""
        defaults = [
            ("Keyboard", "Input", "Connected"),
            ("Mouse", "Input", "Connected"),
            ("Display", "Output", "Connected"),
            ("Hard Disk", "Storage", "Connected"),
            ("USB Drive", "Storage", "Connected"),
            ("Network Adapter", "Network", "Connected"),
            ("Printer", "Output", "Connected"),
            ("Speakers", "Output", "Connected"),
            ("Webcam", "Input", "Disconnected"),
            ("Bluetooth", "Network", "Disconnected"),
        ]
        
        for name, dtype, status in defaults:
            device = IODevice(name, dtype, status)
            self.devices.append(device)
            self.add_log(f"Device '{name}' initialized - Status: {status}")
    
    def refresh_view(self):
        """Refresh the device table"""
        self.device_table.setRowCount(len(self.devices))
        
        for row, device in enumerate(self.devices):
            self.device_table.setItem(row, 0, QTableWidgetItem(device.name))
            self.device_table.setItem(row, 1, QTableWidgetItem(device.device_type))
            
            status_item = QTableWidgetItem(device.status)
            if device.status == "Connected":
                status_item.setForeground(Qt.green)
            else:
                status_item.setForeground(Qt.red)
            self.device_table.setItem(row, 2, status_item)
            
            speed = device.speed if device.status == "Connected" else 0
            self.device_table.setItem(row, 3, QTableWidgetItem(f"{speed} MB/s"))
            self.device_table.setItem(row, 4, QTableWidgetItem(f"{device.data_transferred} MB"))
        
        # Update stats
        connected = sum(1 for d in self.devices if d.status == "Connected")
        disconnected = sum(1 for d in self.devices if d.status == "Disconnected")
        
        self.total_devices_label.setText(f"Total Devices: {len(self.devices)}")
        self.connected_label.setText(f"Connected: {connected}")
        self.disconnected_label.setText(f"Disconnected: {disconnected}")
    
    def simulate_io_activity(self):
        """Simulate I/O activity"""
        for device in self.devices:
            if device.status == "Connected":
                # Random data transfer
                transfer = random.randint(1, 50)
                device.data_transferred += transfer
                
                # Occasionally log activity
                if random.random() < 0.3:
                    self.add_log(f"{device.name}: Transferred {transfer}MB (Total: {device.data_transferred}MB)")
        
        self.refresh_view()
    
    def connect_device(self):
        """Connect a disconnected device"""
        disconnected = [d for d in self.devices if d.status == "Disconnected"]
        if not disconnected:
            QMessageBox.information(self, "Info", "All devices are already connected.")
            return
        
        # Connect the first disconnected device
        device = disconnected[0]
        device.status = "Connected"
        device.connected_at = datetime.now()
        self.add_log(f"Device '{device.name}' connected")
        self.refresh_view()
    
    def disconnect_device(self):
        """Disconnect a connected device"""
        connected = [d for d in self.devices if d.status == "Connected"]
        if not connected:
            QMessageBox.information(self, "Info", "No devices to disconnect.")
            return
        
        # Disconnect the last connected device
        device = connected[-1]
        
        # Don't disconnect essential devices
        if device.name in ["Keyboard", "Mouse", "Display"]:
            QMessageBox.warning(self, "Warning", f"Cannot disconnect essential device: {device.name}")
            return
        
        device.status = "Disconnected"
        device.speed = 0
        self.add_log(f"Device '{device.name}' disconnected")
        self.refresh_view()
    
    def reset_stats(self):
        """Reset all device statistics"""
        for device in self.devices:
            device.data_transferred = 0
        self.log_text.clear()
        self.add_log("All device statistics have been reset")
        self.refresh_view()
    
    def add_log(self, message):
        """Add message to event log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")