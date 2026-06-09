from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QTreeWidget, QTreeWidgetItem, QLabel, QInputDialog,
                             QMessageBox, QSplitter, QTextEdit, QLineEdit)
from PyQt5.QtCore import Qt
from file_system import VirtualDirectory

class FileManager(QWidget):
    """File manager application"""
    def __init__(self, file_system):
        super().__init__()
        self.fs = file_system
        self.init_ui()
        self.refresh_view()
    
    def init_ui(self):
        """Initialize file manager UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Navigation bar
        nav_widget = QWidget()
        nav_widget.setStyleSheet("background-color: #1E1E1E; border-bottom: 1px solid #404040;")
        nav_layout = QHBoxLayout()
        nav_layout.setContentsMargins(10, 5, 10, 5)
        
        title_label = QLabel("📁 Files")
        title_label.setStyleSheet("color: #FFFFFF; font-size: 14px; font-weight: bold;")
        nav_layout.addWidget(title_label)
        
        self.back_btn = QPushButton("◀")
        self.back_btn.setFixedWidth(40)
        self.back_btn.clicked.connect(self.go_back)
        nav_layout.addWidget(self.back_btn)
        
        self.forward_btn = QPushButton("▶")
        self.forward_btn.setFixedWidth(40)
        self.forward_btn.clicked.connect(self.go_forward)
        nav_layout.addWidget(self.forward_btn)
        
        self.up_btn = QPushButton("▲")
        self.up_btn.setFixedWidth(40)
        self.up_btn.clicked.connect(self.go_up)
        nav_layout.addWidget(self.up_btn)
        
        self.home_btn = QPushButton("🏠 Home")
        self.home_btn.clicked.connect(self.go_home)
        nav_layout.addWidget(self.home_btn)
        
        self.refresh_btn = QPushButton("🔄")
        self.refresh_btn.setFixedWidth(40)
        self.refresh_btn.clicked.connect(self.refresh_view)
        nav_layout.addWidget(self.refresh_btn)
        
        # Path bar
        self.path_input = QLineEdit()
        self.path_input.setStyleSheet("""
            QLineEdit {
                background-color: #2B2B2B;
                color: #FFFFFF;
                border: 1px solid #404040;
                border-radius: 3px;
                padding: 5px;
                font-family: 'Consolas';
            }
        """)
        self.path_input.returnPressed.connect(self.navigate_to_path)
        nav_layout.addWidget(self.path_input)
        
        nav_layout.addStretch()
        nav_widget.setLayout(nav_layout)
        layout.addWidget(nav_widget)
        
        # Splitter
        splitter = QSplitter(Qt.Horizontal)
        
        # File tree
        self.file_tree = QTreeWidget()
        self.file_tree.setHeaderLabels(["Name", "Type", "Size", "Modified"])
        self.file_tree.setColumnWidth(0, 250)
        self.file_tree.setColumnWidth(1, 80)
        self.file_tree.setColumnWidth(2, 80)
        self.file_tree.setColumnWidth(3, 150)
        self.file_tree.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.file_tree.itemClicked.connect(self.on_item_clicked)
        self.file_tree.setAlternatingRowColors(True)
        splitter.addWidget(self.file_tree)
        
        # Preview panel
        preview_widget = QWidget()
        preview_layout = QVBoxLayout()
        preview_layout.setContentsMargins(5, 5, 5, 5)
        
        preview_title = QLabel("File Preview")
        preview_title.setStyleSheet("color: #B0B0B0; font-weight: bold; font-size: 14px;")
        preview_layout.addWidget(preview_title)
        
        self.preview_text = QTextEdit()
        self.preview_text.setReadOnly(True)
        self.preview_text.setStyleSheet("""
            QTextEdit {
                background-color: #1E1E1E;
                color: #FFFFFF;
                border: 1px solid #404040;
                font-family: 'Consolas';
                font-size: 13px;
            }
        """)
        self.preview_text.setPlaceholderText("Select a file to preview its contents...")
        preview_layout.addWidget(self.preview_text)
        
        preview_widget.setLayout(preview_layout)
        splitter.addWidget(preview_widget)
        
        layout.addWidget(splitter)
        
        # Action buttons
        action_widget = QWidget()
        action_widget.setStyleSheet("background-color: #1E1E1E; border-top: 1px solid #404040;")
        action_layout = QHBoxLayout()
        action_layout.setContentsMargins(10, 5, 10, 5)
        
        self.new_folder_btn = QPushButton("📁 New Folder")
        self.new_folder_btn.clicked.connect(self.create_folder)
        action_layout.addWidget(self.new_folder_btn)
        
        self.new_file_btn = QPushButton("📄 New File")
        self.new_file_btn.clicked.connect(self.create_file)
        action_layout.addWidget(self.new_file_btn)
        
        self.delete_btn = QPushButton("🗑 Delete")
        self.delete_btn.clicked.connect(self.delete_item)
        self.delete_btn.setStyleSheet("background-color: #F44336;")
        action_layout.addWidget(self.delete_btn)
        
        self.rename_btn = QPushButton("✏ Rename")
        self.rename_btn.clicked.connect(self.rename_item)
        action_layout.addWidget(self.rename_btn)
        
        action_layout.addStretch()
        
        file_info_label = QLabel("File Manager - OS Simulator")
        file_info_label.setStyleSheet("color: #B0B0B0;")
        action_layout.addWidget(file_info_label)
        
        action_widget.setLayout(action_layout)
        layout.addWidget(action_widget)
        
        self.setLayout(layout)
    
    def refresh_view(self):
        """Refresh the file tree view"""
        self.file_tree.clear()
        current_path = self.fs.get_current_path()
        self.path_input.setText(current_path)
        
        # Add parent directory
        if self.fs.current_directory != self.fs.root:
            parent_item = QTreeWidgetItem(self.file_tree)
            parent_item.setText(0, "📁 ..")
            parent_item.setText(1, "DIR")
            parent_item.setText(2, "-")
            parent_item.setText(3, "")
            parent_item.setData(0, Qt.UserRole, "..")
        
        # Add contents
        items, _ = self.fs.list_directory()
        if items:
            # Sort: directories first, then files
            dirs = [i for i in items if i['type'] == 'DIR']
            files = [i for i in items if i['type'] == 'FILE']
            
            for item in dirs + files:
                tree_item = QTreeWidgetItem(self.file_tree)
                icon = "📁" if item['type'] == 'DIR' else "📄"
                tree_item.setText(0, f"{icon} {item['name']}")
                tree_item.setText(1, item['type'])
                tree_item.setText(2, str(item['size']) if item['type'] == 'FILE' else "-")
                tree_item.setText(3, item['modified'])
                tree_item.setData(0, Qt.UserRole, item['name'])
    
    def on_item_double_clicked(self, item, column):
        """Handle double-click on tree item"""
        name = item.data(0, Qt.UserRole)
        
        if name == "..":
            self.go_up()
            return
        
        node = self.fs.get_node(name)
        
        if node and isinstance(node, VirtualDirectory):
            self.fs.change_directory(name)
            self.refresh_view()
        elif node:
            content, _ = self.fs.read_file(name)
            if content is not None:
                self.preview_text.setText(content)
    
    def on_item_clicked(self, item, column):
        """Handle single click - show preview"""
        name = item.data(0, Qt.UserRole)
        
        if name and name != "..":
            node = self.fs.get_node(name)
            if node and not isinstance(node, VirtualDirectory):
                content, _ = self.fs.read_file(name)
                if content is not None:
                    self.preview_text.setText(content)
                else:
                    self.preview_text.clear()
            else:
                self.preview_text.clear()
    
    def navigate_to_path(self):
        """Navigate to the path in the path input"""
        path = self.path_input.text()
        success, error = self.fs.change_directory(path)
        if not success:
            QMessageBox.warning(self, "Error", error)
        self.refresh_view()
    
    def go_back(self):
        """Go back in history"""
        self.go_up()
    
    def go_forward(self):
        """Go forward (alias for home for simplicity)"""
        self.go_home()
    
    def go_up(self):
        """Go to parent directory"""
        if self.fs.current_directory.parent:
            self.fs.current_directory = self.fs.current_directory.parent
            self.refresh_view()
    
    def go_home(self):
        """Go to home directory"""
        self.fs.change_directory("/home/user")
        self.refresh_view()
    
    def create_folder(self):
        """Create a new folder"""
        name, ok = QInputDialog.getText(self, "New Folder", "Enter folder name:")
        if ok and name:
            success, message = self.fs.create_directory(name)
            if success:
                self.refresh_view()
            else:
                QMessageBox.warning(self, "Error", message)
    
    def create_file(self):
        """Create a new file"""
        name, ok = QInputDialog.getText(self, "New File", "Enter file name:")
        if ok and name:
            content, ok2 = QInputDialog.getMultiLineText(self, "File Content", 
                                                          "Enter file content (optional):", "")
            if ok2:
                success, message = self.fs.create_file(name, content)
                if success:
                    self.refresh_view()
                else:
                    QMessageBox.warning(self, "Error", message)
    
    def delete_item(self):
        """Delete selected item"""
        selected = self.file_tree.selectedItems()
        if not selected:
            QMessageBox.information(self, "Info", "Please select an item to delete.")
            return
        
        item = selected[0]
        name = item.data(0, Qt.UserRole)
        
        if name == "..":
            return
        
        reply = QMessageBox.question(self, "Confirm Delete", 
                                     f"Are you sure you want to delete '{name}'?",
                                     QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            success, message = self.fs.delete(name)
            if success:
                self.refresh_view()
                self.preview_text.clear()
            else:
                QMessageBox.warning(self, "Error", message)
    
    def rename_item(self):
        """Rename selected item"""
        QMessageBox.information(self, "Info", "Rename feature: Delete and recreate with new name.")