from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QProgressBar, QPushButton, QTableWidget,
                             QTableWidgetItem, QHeaderView, QMessageBox,
                             QGroupBox, QInputDialog)
from PyQt5.QtCore import Qt, QTimer
import random

class MemoryBlock:
    """Represents a memory block"""
    def __init__(self, start_addr, size, status="Free", process_name=""):
        self.start_addr = start_addr
        self.size = size
        self.status = status
        self.process_name = process_name

class MemoryManager(QWidget):
    """Memory management visualization"""
    def __init__(self):
        super().__init__()
        self.total_memory = 8192  # 8 GB in MB
        self.memory_blocks = []
        self.init_ui()
        self.initialize_memory()
        self.refresh_view()
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.auto_refresh)
        self.timer.start(3000)
    
    def init_ui(self):
        """Initialize memory manager UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Title
        title_label = QLabel("🧠 Memory Manager")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title_label)
        
        # Memory usage overview
        overview_group = QGroupBox("Memory Overview")
        overview_layout = QVBoxLayout()
        
        # Usage bar
        self.memory_bar = QProgressBar()
        self.memory_bar.setMaximum(self.total_memory)
        self.memory_bar.setValue(0)
        self.memory_bar.setTextVisible(True)
        self.memory_bar.setFormat("Used: %v MB / %m MB (%p%)")
        overview_layout.addWidget(self.memory_bar)
        
        # Stats
        stats_layout = QHBoxLayout()
        
        self.total_mem_label = QLabel(f"Total: {self.total_memory} MB")
        self.total_mem_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #0078D4;")
        stats_layout.addWidget(self.total_mem_label)
        
        self.used_mem_label = QLabel("Used: 0 MB")
        self.used_mem_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #F44336;")
        stats_layout.addWidget(self.used_mem_label)
        
        self.free_mem_label = QLabel("Free: 0 MB")
        self.free_mem_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #4CAF50;")
        stats_layout.addWidget(self.free_mem_label)
        
        stats_layout.addStretch()
        overview_layout.addLayout(stats_layout)
        overview_group.setLayout(overview_layout)
        layout.addWidget(overview_group)
        
        # Memory visualization blocks
        viz_group = QGroupBox("Memory Blocks Visualization")
        self.viz_layout = QHBoxLayout()
        self.viz_layout.setSpacing(2)
        viz_group.setLayout(self.viz_layout)
        layout.addWidget(viz_group)
        
        # Memory allocation table
        table_group = QGroupBox("Memory Allocation Table")
        table_layout = QVBoxLayout()
        
        self.memory_table = QTableWidget()
        self.memory_table.setColumnCount(4)
        self.memory_table.setHorizontalHeaderLabels([
            "Start Address", "Size (MB)", "Status", "Process"
        ])
        self.memory_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.memory_table.setAlternatingRowColors(True)
        table_layout.addWidget(self.memory_table)
        
        table_group.setLayout(table_layout)
        layout.addWidget(table_group)
        
        # Action buttons
        button_group = QGroupBox("Memory Operations")
        button_layout = QHBoxLayout()
        
        self.allocate_btn = QPushButton("📥 Allocate Memory")
        self.allocate_btn.clicked.connect(self.allocate_memory)
        self.allocate_btn.setStyleSheet("background-color: #4CAF50; font-weight: bold;")
        button_layout.addWidget(self.allocate_btn)
        
        self.free_btn = QPushButton("🗑 Free Memory")
        self.free_btn.clicked.connect(self.free_memory)
        self.free_btn.setStyleSheet("background-color: #F44336; font-weight: bold;")
        button_layout.addWidget(self.free_btn)
        
        self.defragment_btn = QPushButton("🔧 Defragment")
        self.defragment_btn.clicked.connect(self.defragment_memory)
        self.defragment_btn.setStyleSheet("background-color: #FF9800; font-weight: bold;")
        button_layout.addWidget(self.defragment_btn)
        
        self.reset_btn = QPushButton("🔄 Reset")
        self.reset_btn.clicked.connect(self.reset_memory)
        button_layout.addWidget(self.reset_btn)
        
        button_group.setLayout(button_layout)
        layout.addWidget(button_group)
        
        self.setLayout(layout)
    
    def initialize_memory(self):
        """Initialize memory with some allocated blocks"""
        self.memory_blocks = []
        
        # Create some allocated blocks
        allocations = [
            ("System Reserved", 256),
            ("Desktop GUI", 120),
            ("Terminal", 45),
            ("File Manager", 38),
            ("Network Service", 28),
            ("Background Tasks", 64),
        ]
        
        current_addr = 0
        for proc_name, size in allocations:
            self.memory_blocks.append(
                MemoryBlock(current_addr, size, "Allocated", proc_name)
            )
            current_addr += size
        
        # Add remaining as free
        remaining = self.total_memory - current_addr
        if remaining > 0:
            self.memory_blocks.append(
                MemoryBlock(current_addr, remaining, "Free", "")
            )
    
    def refresh_view(self):
        """Refresh memory visualization"""
        # Clear visualization
        for i in reversed(range(self.viz_layout.count())):
            widget = self.viz_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        # Calculate stats
        total_used = sum(b.size for b in self.memory_blocks if b.status == "Allocated")
        total_free = sum(b.size for b in self.memory_blocks if b.status == "Free")
        
        # Update labels and progress bar
        self.memory_bar.setValue(total_used)
        self.used_mem_label.setText(f"Used: {total_used} MB")
        self.free_mem_label.setText(f"Free: {total_free} MB")
        
        # Create visual blocks
        for block in self.memory_blocks:
            block_widget = QLabel()
            block_widget.setFixedHeight(60)
            
            # Calculate width based on size
            width_percent = (block.size / self.total_memory) * 100
            block_widget.setMinimumWidth(max(int(width_percent * 10), 50))
            
            # Set color based on status
            if block.status == "Allocated":
                color = "#E95420"
                text = f"{block.process_name}\n{block.size}MB"
            else:
                color = "#4CAF50"
                text = f"Free\n{block.size}MB"
            
            block_widget.setStyleSheet(f"""
                QLabel {{
                    background-color: {color};
                    border: 2px solid #FFFFFF;
                    border-radius: 5px;
                    color: white;
                    font-size: 10px;
                    font-weight: bold;
                    padding: 5px;
                }}
            """)
            block_widget.setText(text)
            block_widget.setAlignment(Qt.AlignCenter)
            block_widget.setToolTip(f"Start: {block.start_addr}MB, Size: {block.size}MB, Status: {block.status}")
            
            self.viz_layout.addWidget(block_widget)
        
        self.viz_layout.addStretch()
        
        # Update table
        self.memory_table.setRowCount(len(self.memory_blocks))
        for row, block in enumerate(self.memory_blocks):
            self.memory_table.setItem(row, 0, QTableWidgetItem(f"0x{block.start_addr:04X}"))
            self.memory_table.setItem(row, 1, QTableWidgetItem(f"{block.size} MB"))
            
            status_item = QTableWidgetItem(block.status)
            if block.status == "Allocated":
                status_item.setForeground(Qt.red)
            else:
                status_item.setForeground(Qt.green)
            self.memory_table.setItem(row, 2, status_item)
            
            self.memory_table.setItem(row, 3, QTableWidgetItem(block.process_name))
    
    def auto_refresh(self):
        """Auto refresh to simulate memory changes"""
        # Randomly change some free memory sizes slightly
        for block in self.memory_blocks:
            if block.status == "Free" and block.size > 10:
                change = random.randint(-5, 5)
                block.size = max(10, block.size + change)
        self.refresh_view()
    
    def allocate_memory(self):
        """Allocate memory"""
        name, ok = QInputDialog.getText(self, "Allocate Memory", "Process name:")
        if not ok or not name:
            return
        
        size, ok = QInputDialog.getInt(self, "Allocate Memory", 
                                        "Size (MB):", min=1, max=2048, value=100)
        if not ok:
            return
        
        # Find a free block large enough
        for i, block in enumerate(self.memory_blocks):
            if block.status == "Free" and block.size >= size:
                # Split the block
                new_block = MemoryBlock(block.start_addr, size, "Allocated", name)
                
                if block.size > size:
                    remaining = MemoryBlock(block.start_addr + size, 
                                           block.size - size, "Free", "")
                    self.memory_blocks[i:i+1] = [new_block, remaining]
                else:
                    self.memory_blocks[i] = new_block
                
                self.refresh_view()
                return
        
        QMessageBox.warning(self, "Error", f"Not enough contiguous memory for {size}MB!")
    
    def free_memory(self):
        """Free allocated memory"""
        name, ok = QInputDialog.getText(self, "Free Memory", "Enter process name to free:")
        if not ok or not name:
            return
        
        freed = False
        for block in self.memory_blocks:
            if block.status == "Allocated" and block.process_name == name:
                block.status = "Free"
                block.process_name = ""
                freed = True
        
        if freed:
            self.merge_free_blocks()
            self.refresh_view()
        else:
            QMessageBox.warning(self, "Error", f"No allocated memory found for '{name}'")
    
    def merge_free_blocks(self):
        """Merge adjacent free blocks"""
        i = 0
        while i < len(self.memory_blocks) - 1:
            if self.memory_blocks[i].status == "Free" and self.memory_blocks[i+1].status == "Free":
                self.memory_blocks[i].size += self.memory_blocks[i+1].size
                del self.memory_blocks[i+1]
            else:
                i += 1
    
    def defragment_memory(self):
        """Defragment memory"""
        QMessageBox.information(self, "Defragment", 
                                "Defragmentation would move allocated blocks together.\n"
                                "This is a simulation demonstration.")
    
    def reset_memory(self):
        """Reset memory to initial state"""
        self.memory_blocks = []
        self.initialize_memory()
        self.refresh_view()