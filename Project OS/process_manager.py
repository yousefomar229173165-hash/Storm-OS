from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTableWidget, QTableWidgetItem, QLabel, QHeaderView,
                             QMessageBox, QInputDialog, QGroupBox)
from PyQt5.QtCore import Qt, QTimer
import random
from datetime import datetime

class SimulatedProcess:
    """Represents a simulated process"""
    def __init__(self, pid, name, memory_usage, cpu_usage, status="Running"):
        self.pid = pid
        self.name = name
        self.memory_usage = memory_usage
        self.cpu_usage = cpu_usage
        self.status = status
        self.created_at = datetime.now()
        self.user = "user"

class ProcessManager(QWidget):
    """Process management application"""
    def __init__(self):
        super().__init__()
        self.processes = []
        self.next_pid = 1
        self.init_ui()
        self.create_default_processes()
        self.refresh_table()
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.auto_refresh)
        self.timer.start(2000)
    
    def init_ui(self):
        """Initialize process manager UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Title
        title_label = QLabel("⚙️ Process Manager")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title_label)
        
        # Stats group
        stats_group = QGroupBox("System Statistics")
        stats_layout = QHBoxLayout()
        
        self.total_label = QLabel("Total: 0")
        self.total_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #0078D4;")
        stats_layout.addWidget(self.total_label)
        
        self.running_label = QLabel("Running: 0")
        self.running_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
        stats_layout.addWidget(self.running_label)
        
        self.sleeping_label = QLabel("Sleeping: 0")
        self.sleeping_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #FFC107;")
        stats_layout.addWidget(self.sleeping_label)
        
        self.stopped_label = QLabel("Stopped: 0")
        self.stopped_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #F44336;")
        stats_layout.addWidget(self.stopped_label)
        
        stats_layout.addStretch()
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # Process table
        self.process_table = QTableWidget()
        self.process_table.setColumnCount(7)
        self.process_table.setHorizontalHeaderLabels([
            "PID", "Name", "User", "CPU %", "Memory (MB)", "Status", "Started"
        ])
        self.process_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.process_table.setAlternatingRowColors(True)
        self.process_table.setSelectionBehavior(QTableWidget.SelectRows)
        layout.addWidget(self.process_table)
        
        # Action buttons
        button_group = QGroupBox("Process Controls")
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("▶ Start New Process")
        self.start_btn.clicked.connect(self.start_process)
        self.start_btn.setStyleSheet("background-color: #4CAF50; font-weight: bold;")
        button_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("⏹ Stop Process")
        self.stop_btn.clicked.connect(self.stop_process)
        self.stop_btn.setStyleSheet("background-color: #F44336; font-weight: bold;")
        button_layout.addWidget(self.stop_btn)
        
        self.restart_btn = QPushButton("🔄 Restart")
        self.restart_btn.clicked.connect(self.restart_process)
        self.restart_btn.setStyleSheet("background-color: #FF9800; font-weight: bold;")
        button_layout.addWidget(self.restart_btn)
        
        self.suspend_btn = QPushButton("⏸ Suspend")
        self.suspend_btn.clicked.connect(self.suspend_process)
        button_layout.addWidget(self.suspend_btn)
        
        self.resume_btn = QPushButton("▶ Resume")
        self.resume_btn.clicked.connect(self.resume_process)
        self.resume_btn.setStyleSheet("background-color: #2196F3; font-weight: bold;")
        button_layout.addWidget(self.resume_btn)
        
        self.kill_btn = QPushButton("💀 Kill All")
        self.kill_btn.clicked.connect(self.kill_all)
        self.kill_btn.setStyleSheet("background-color: #9C27B0; font-weight: bold;")
        button_layout.addWidget(self.kill_btn)
        
        button_group.setLayout(button_layout)
        layout.addWidget(button_group)
        
        self.setLayout(layout)
    
    def create_default_processes(self):
        """Create default processes"""
        defaults = [
            ("systemd", 256, 0.5, "Running"),
            ("terminal", 45, 2.3, "Running"),
            ("file_manager", 38, 1.2, "Running"),
            ("desktop_gui", 120, 3.5, "Running"),
            ("network_manager", 28, 0.8, "Running"),
            ("background_task", 15, 0.1, "Sleeping"),
            ("update_checker", 22, 0.3, "Sleeping"),
            ("log_service", 18, 0.4, "Running"),
            ("cron_daemon", 12, 0.2, "Sleeping"),
            ("ssh_service", 35, 0.6, "Running"),
        ]
        
        for name, memory, cpu, status in defaults:
            process = SimulatedProcess(self.next_pid, name, memory, cpu, status)
            self.processes.append(process)
            self.next_pid += 1
    
    def refresh_table(self):
        """Refresh the process table"""
        self.process_table.setRowCount(len(self.processes))
        
        for row, process in enumerate(self.processes):
            self.process_table.setItem(row, 0, QTableWidgetItem(str(process.pid)))
            self.process_table.setItem(row, 1, QTableWidgetItem(process.name))
            self.process_table.setItem(row, 2, QTableWidgetItem(process.user))
            self.process_table.setItem(row, 3, QTableWidgetItem(f"{process.cpu_usage}%"))
            self.process_table.setItem(row, 4, QTableWidgetItem(f"{process.memory_usage} MB"))
            
            status_item = QTableWidgetItem(process.status)
            if process.status == "Running":
                status_item.setForeground(Qt.green)
            elif process.status == "Sleeping":
                status_item.setForeground(Qt.yellow)
            elif process.status == "Suspended":
                status_item.setForeground(Qt.gray)
            elif process.status == "Stopped":
                status_item.setForeground(Qt.red)
            self.process_table.setItem(row, 5, status_item)
            
            self.process_table.setItem(row, 6, 
                QTableWidgetItem(process.created_at.strftime("%H:%M:%S")))
        
        # Update stats
        running = sum(1 for p in self.processes if p.status == "Running")
        sleeping = sum(1 for p in self.processes if p.status == "Sleeping")
        stopped = sum(1 for p in self.processes if p.status == "Stopped")
        
        self.total_label.setText(f"Total: {len(self.processes)}")
        self.running_label.setText(f"Running: {running}")
        self.sleeping_label.setText(f"Sleeping: {sleeping}")
        self.stopped_label.setText(f"Stopped: {stopped}")
    
    def auto_refresh(self):
        """Auto refresh to simulate changes"""
        for process in self.processes:
            if process.status == "Running":
                process.cpu_usage = round(random.uniform(0.1, 5.0), 1)
        self.refresh_table()
    
    def get_selected_process(self):
        """Get selected process"""
        selected_rows = self.process_table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.information(self, "Info", "Please select a process first.")
            return None
        
        row = selected_rows[0].row()
        if row < len(self.processes):
            return self.processes[row]
        return None
    
    def start_process(self):
        """Start a new process"""
        name, ok = QInputDialog.getText(self, "New Process", "Enter process name:")
        if ok and name:
            memory = random.randint(10, 200)
            cpu = round(random.uniform(0.1, 5.0), 1)
            process = SimulatedProcess(self.next_pid, name, memory, cpu, "Running")
            self.processes.append(process)
            self.next_pid += 1
            self.refresh_table()
    
    def stop_process(self):
        """Stop a process"""
        process = self.get_selected_process()
        if process:
            process.status = "Stopped"
            process.cpu_usage = 0
            self.refresh_table()
    
    def restart_process(self):
        """Restart a process"""
        process = self.get_selected_process()
        if process:
            process.status = "Running"
            process.cpu_usage = round(random.uniform(0.1, 5.0), 1)
            self.refresh_table()
    
    def suspend_process(self):
        """Suspend a process"""
        process = self.get_selected_process()
        if process:
            process.status = "Suspended"
            process.cpu_usage = 0
            self.refresh_table()
    
    def resume_process(self):
        """Resume a process"""
        process = self.get_selected_process()
        if process:
            if process.status in ["Suspended", "Sleeping", "Stopped"]:
                process.status = "Running"
                process.cpu_usage = round(random.uniform(0.1, 5.0), 1)
                self.refresh_table()
    
    def kill_all(self):
        """Kill all processes"""
        reply = QMessageBox.question(self, "Confirm", 
                                     "Are you sure you want to kill ALL processes?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            for process in self.processes:
                process.status = "Stopped"
                process.cpu_usage = 0
            self.refresh_table()