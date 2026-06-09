from datetime import datetime

class VirtualFile:
    """Represents a file in the virtual file system"""
    def __init__(self, name, content="", parent=None):
        self.name = name
        self.content = content
        self.parent = parent
        self.created_at = datetime.now()
        self.modified_at = datetime.now()
        self.size = len(content)
        self.is_directory = False

class VirtualDirectory:
    """Represents a directory in the virtual file system"""
    def __init__(self, name, parent=None):
        self.name = name
        self.parent = parent
        self.children = {}
        self.created_at = datetime.now()
        self.modified_at = datetime.now()
        self.is_directory = True

class FileSystem:
    """Simulated file system"""
    def __init__(self):
        self.root = VirtualDirectory("/")
        self.current_directory = self.root
        self.create_default_structure()
    
    def create_default_structure(self):
        """Create default Linux-like directory structure"""
        self.create_directory("/home")
        self.create_directory("/home/user")
        self.create_directory("/home/user/Documents")
        self.create_directory("/home/user/Downloads")
        self.create_directory("/home/user/Pictures")
        self.create_directory("/home/user/Desktop")
        self.create_directory("/home/user/Music")
        self.create_directory("/home/user/Videos")
        
        self.create_file("/home/user/Documents/readme.txt", 
                        "Welcome to OS Simulator!\nThis is a simulated file system.\nEnjoy exploring!")
        self.create_file("/home/user/Documents/notes.txt", 
                        "Project Notes:\n- Create OS simulator\n- Add Linux features\n- Submit on time")
        self.create_file("/home/user/Desktop/welcome.txt", 
                        "Welcome to your simulated desktop!\nRight-click to see options.")
        self.create_file("/home/user/Documents/todo.txt", 
                        "TODO:\n1. Complete project\n2. Take screenshots\n3. Write report\n4. Submit")
        
        self.change_directory("/home/user")
    
    def get_node(self, path):
        """Get a file or directory node from path"""
        if not path:
            return self.current_directory
        
        if path.startswith("/"):
            current = self.root
            parts = path.strip("/").split("/")
        else:
            current = self.current_directory
            parts = path.strip("/").split("/")
        
        for part in parts:
            if not part or part == ".":
                continue
            if part == "..":
                if current.parent:
                    current = current.parent
                continue
            
            if isinstance(current, VirtualDirectory) and part in current.children:
                current = current.children[part]
            else:
                return None
        
        return current
    
    def create_directory(self, path):
        """Create a new directory"""
        if "/" in path:
            parts = path.rsplit("/", 1)
            parent_path = parts[0]
            dir_name = parts[1]
        else:
            parent_path = ""
            dir_name = path
        
        if not parent_path or parent_path == "":
            parent_path = "/" if path.startswith("/") else ""
        
        parent = self.get_node(parent_path)
        
        if not parent or not isinstance(parent, VirtualDirectory):
            return False, "Parent directory not found"
        
        if dir_name in parent.children:
            return False, "Directory already exists"
        
        new_dir = VirtualDirectory(dir_name, parent)
        parent.children[dir_name] = new_dir
        return True, f"Directory '{dir_name}' created"
    
    def create_file(self, path, content=""):
        """Create a new file"""
        if "/" in path:
            parts = path.rsplit("/", 1)
            parent_path = parts[0]
            file_name = parts[1]
        else:
            parent_path = ""
            file_name = path
        
        if not parent_path or parent_path == "":
            parent_path = "/" if path.startswith("/") else ""
        
        parent = self.get_node(parent_path)
        
        if not parent or not isinstance(parent, VirtualDirectory):
            return False, "Parent directory not found"
        
        if file_name in parent.children:
            return False, "File already exists"
        
        new_file = VirtualFile(file_name, content, parent)
        parent.children[file_name] = new_file
        return True, f"File '{file_name}' created"
    
    def delete(self, path):
        """Delete a file or directory"""
        node = self.get_node(path)
        
        if not node:
            return False, "Path not found"
        
        if node == self.root:
            return False, "Cannot delete root directory"
        
        if isinstance(node, VirtualDirectory) and node.children:
            return False, "Directory is not empty"
        
        if node.parent:
            del node.parent.children[node.name]
            return True, f"Deleted '{node.name}'"
        
        return False, "Could not delete"
    
    def list_directory(self, path=None):
        """List contents of a directory"""
        if path:
            node = self.get_node(path)
        else:
            node = self.current_directory
        
        if not node or not isinstance(node, VirtualDirectory):
            return None, "Not a directory"
        
        items = []
        for name, child in node.children.items():
            item_type = "DIR" if child.is_directory else "FILE"
            size = child.size if hasattr(child, 'size') else 0
            items.append({
                'name': name,
                'type': item_type,
                'size': size,
                'modified': child.modified_at.strftime("%Y-%m-%d %H:%M")
            })
        
        return items, None
    
    def change_directory(self, path):
        """Change current directory"""
        node = self.get_node(path)
        
        if not path:
            return True, ""
        
        if node and isinstance(node, VirtualDirectory):
            self.current_directory = node
            return True, ""
        
        return False, f"Directory not found: {path}"
    
    def get_current_path(self):
        """Get absolute path of current directory"""
        path_parts = []
        current = self.current_directory
        
        while current:
            if current == self.root:
                path_parts.append("")
                break
            path_parts.append(current.name)
            current = current.parent
        
        path_parts.reverse()
        if len(path_parts) == 1 and path_parts[0] == "":
            return "/"
        return "/".join(path_parts)
    
    def read_file(self, path):
        """Read content of a file"""
        node = self.get_node(path)
        
        if not node:
            return None, "File not found"
        
        if isinstance(node, VirtualDirectory):
            return None, "Cannot read a directory"
        
        return node.content, None
    
    def write_file(self, path, content):
        """Write content to a file"""
        node = self.get_node(path)
        
        if not node:
            return False, "File not found"
        
        if isinstance(node, VirtualDirectory):
            return False, "Cannot write to a directory"
        
        node.content = content
        node.size = len(content)
        node.modified_at = datetime.now()
        return True, "File updated"