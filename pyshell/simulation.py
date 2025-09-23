"""
Simulation module for PyShell.

This module provides fake/simulated data for filesystem operations and system monitoring,
allowing PyShell to run without accessing real OS data. Perfect for demos, testing,
or educational purposes.
"""

import os
import random
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional


class SimulatedFileSystem:
    """Simulates a file system structure in memory."""
    
    def __init__(self):
        """Initialize with a sample directory structure."""
        self.files = {
            '/': {
                'type': 'directory',
                'contents': ['home', 'usr', 'var', 'tmp', 'etc'],
                'size': 4096,
                'modified': time.time() - 86400 * 30,
                'permissions': 'drwxr-xr-x'
            },
            '/home': {
                'type': 'directory', 
                'contents': ['user', 'admin'],
                'size': 4096,
                'modified': time.time() - 86400 * 15,
                'permissions': 'drwxr-xr-x'
            },
            '/home/user': {
                'type': 'directory',
                'contents': ['documents', 'downloads', 'pictures', 'projects', 'readme.txt', 'config.json'],
                'size': 4096,
                'modified': time.time() - 86400 * 2,
                'permissions': 'drwxr-xr-x'
            },
            '/home/user/documents': {
                'type': 'directory',
                'contents': ['report.pdf', 'notes.txt', 'presentation.pptx'],
                'size': 4096,
                'modified': time.time() - 86400 * 5,
                'permissions': 'drwxr-xr-x'
            },
            '/home/user/downloads': {
                'type': 'directory',
                'contents': ['installer.exe', 'image.jpg', 'archive.zip'],
                'size': 4096,
                'modified': time.time() - 86400,
                'permissions': 'drwxr-xr-x'
            },
            '/home/user/projects': {
                'type': 'directory',
                'contents': ['webapp', 'scripts', 'data_analysis'],
                'size': 4096,
                'modified': time.time() - 3600,
                'permissions': 'drwxr-xr-x'
            },
            '/home/user/readme.txt': {
                'type': 'file',
                'content': 'Welcome to PyShell Simulation!\n\nThis is a simulated file system.\nYou can explore directories and files safely.\n\nTry commands like:\n- ls\n- cd documents\n- cat readme.txt\n- mkdir new_folder\n',
                'size': 198,
                'modified': time.time() - 3600 * 6,
                'permissions': '-rw-r--r--'
            },
            '/home/user/config.json': {
                'type': 'file',
                'content': '{\n  "theme": "dark",\n  "language": "en",\n  "auto_save": true,\n  "debug_mode": false\n}',
                'size': 87,
                'modified': time.time() - 3600 * 12,
                'permissions': '-rw-r--r--'
            },
            '/home/user/documents/report.pdf': {
                'type': 'file',
                'content': '[Binary PDF content - cannot display]',
                'size': 2048576,
                'modified': time.time() - 86400 * 3,
                'permissions': '-rw-r--r--'
            },
            '/home/user/documents/notes.txt': {
                'type': 'file',
                'content': 'Meeting Notes - Project Planning\n\n1. Define project scope\n2. Set milestones\n3. Assign team members\n4. Review timeline\n\nNext meeting: Friday 2PM\n',
                'size': 156,
                'modified': time.time() - 86400 * 2,
                'permissions': '-rw-r--r--'
            },
            '/usr': {
                'type': 'directory',
                'contents': ['bin', 'lib', 'share'],
                'size': 4096,
                'modified': time.time() - 86400 * 60,
                'permissions': 'drwxr-xr-x'
            },
            '/tmp': {
                'type': 'directory',
                'contents': ['temp_file.tmp', 'cache'],
                'size': 4096,
                'modified': time.time() - 1800,
                'permissions': 'drwxrwxrwx'
            }
        }
        
        # Start in user home directory
        self.current_directory = '/home/user'
    
    def normalize_path(self, path: str) -> str:
        """Normalize a path (handle .., ., etc.)."""
        if not path.startswith('/'):
            # Relative path
            path = os.path.join(self.current_directory, path)
        
        # Simple normalization (remove double slashes, handle ..)
        parts = []
        for part in path.split('/'):
            if part == '' or part == '.':
                continue
            elif part == '..':
                if parts:
                    parts.pop()
            else:
                parts.append(part)
        
        result = '/' + '/'.join(parts) if parts else '/'
        return result
    
    def exists(self, path: str) -> bool:
        """Check if a path exists."""
        normalized = self.normalize_path(path)
        return normalized in self.files
    
    def is_directory(self, path: str) -> bool:
        """Check if a path is a directory."""
        normalized = self.normalize_path(path)
        return normalized in self.files and self.files[normalized]['type'] == 'directory'
    
    def is_file(self, path: str) -> bool:
        """Check if a path is a file."""
        normalized = self.normalize_path(path)
        return normalized in self.files and self.files[normalized]['type'] == 'file'
    
    def list_directory(self, path: str = None) -> List[str]:
        """List contents of a directory."""
        if path is None:
            path = self.current_directory
        
        normalized = self.normalize_path(path)
        if not self.exists(normalized):
            raise FileNotFoundError(f"Directory not found: {path}")
        
        if not self.is_directory(normalized):
            raise NotADirectoryError(f"Not a directory: {path}")
        
        return self.files[normalized]['contents'][:]
    
    def get_file_info(self, path: str) -> Dict[str, Any]:
        """Get file/directory information."""
        normalized = self.normalize_path(path)
        if not self.exists(normalized):
            raise FileNotFoundError(f"Path not found: {path}")
        
        info = self.files[normalized].copy()
        info['path'] = normalized
        info['name'] = os.path.basename(normalized) or 'root'
        return info
    
    def read_file(self, path: str) -> str:
        """Read file content."""
        normalized = self.normalize_path(path)
        if not self.exists(normalized):
            raise FileNotFoundError(f"File not found: {path}")
        
        if not self.is_file(normalized):
            raise IsADirectoryError(f"Is a directory: {path}")
        
        return self.files[normalized]['content']
    
    def create_directory(self, path: str):
        """Create a directory."""
        normalized = self.normalize_path(path)
        if self.exists(normalized):
            raise FileExistsError(f"Directory already exists: {path}")
        
        # Check if parent exists
        parent = os.path.dirname(normalized)
        if parent != '/' and not self.exists(parent):
            raise FileNotFoundError(f"Parent directory not found: {parent}")
        
        # Create directory
        self.files[normalized] = {
            'type': 'directory',
            'contents': [],
            'size': 4096,
            'modified': time.time(),
            'permissions': 'drwxr-xr-x'
        }
        
        # Add to parent's contents
        if parent in self.files:
            self.files[parent]['contents'].append(os.path.basename(normalized))
    
    def create_file(self, path: str, content: str = ""):
        """Create a file."""
        normalized = self.normalize_path(path)
        if self.exists(normalized):
            # File exists, just update timestamp
            self.files[normalized]['modified'] = time.time()
            return
        
        # Check if parent exists
        parent = os.path.dirname(normalized)
        if parent != '/' and not self.exists(parent):
            raise FileNotFoundError(f"Parent directory not found: {parent}")
        
        # Create file
        self.files[normalized] = {
            'type': 'file',
            'content': content,
            'size': len(content),
            'modified': time.time(),
            'permissions': '-rw-r--r--'
        }
        
        # Add to parent's contents
        if parent in self.files:
            self.files[parent]['contents'].append(os.path.basename(normalized))
    
    def remove_file(self, path: str):
        """Remove a file."""
        normalized = self.normalize_path(path)
        if not self.exists(normalized):
            raise FileNotFoundError(f"File not found: {path}")
        
        if self.is_directory(normalized) and self.files[normalized]['contents']:
            raise OSError(f"Directory not empty: {path}")
        
        # Remove from parent's contents
        parent = os.path.dirname(normalized)
        if parent in self.files:
            filename = os.path.basename(normalized)
            if filename in self.files[parent]['contents']:
                self.files[parent]['contents'].remove(filename)
        
        # Remove the file/directory
        del self.files[normalized]


class SimulatedSystemInfo:
    """Simulates system information and processes."""
    
    def __init__(self):
        """Initialize with fake system data."""
        self.boot_time = time.time() - 86400 * 2.5  # System "booted" 2.5 days ago
        self.processes = self._generate_fake_processes()
        self.cpu_cores = 8
        self.total_memory = 16 * 1024 * 1024 * 1024  # 16GB
        self.total_disk = 500 * 1024 * 1024 * 1024   # 500GB
    
    def _generate_fake_processes(self) -> List[Dict[str, Any]]:
        """Generate fake process data."""
        fake_processes = [
            {'pid': 1, 'name': 'systemd', 'username': 'root', 'cpu_percent': 0.1, 'memory_percent': 0.2, 'status': 'sleeping'},
            {'pid': 234, 'name': 'kernel_task', 'username': 'root', 'cpu_percent': 0.0, 'memory_percent': 0.0, 'status': 'running'},
            {'pid': 456, 'name': 'chrome', 'username': 'user', 'cpu_percent': 15.3, 'memory_percent': 12.8, 'status': 'running'},
            {'pid': 789, 'name': 'python', 'username': 'user', 'cpu_percent': 8.7, 'memory_percent': 3.2, 'status': 'running'},
            {'pid': 1012, 'name': 'vscode', 'username': 'user', 'cpu_percent': 5.4, 'memory_percent': 8.1, 'status': 'running'},
            {'pid': 1234, 'name': 'firefox', 'username': 'user', 'cpu_percent': 12.1, 'memory_percent': 9.6, 'status': 'running'},
            {'pid': 1456, 'name': 'spotify', 'username': 'user', 'cpu_percent': 2.3, 'memory_percent': 4.5, 'status': 'sleeping'},
            {'pid': 1678, 'name': 'docker', 'username': 'root', 'cpu_percent': 3.8, 'memory_percent': 2.1, 'status': 'running'},
            {'pid': 1890, 'name': 'nginx', 'username': 'www-data', 'cpu_percent': 1.2, 'memory_percent': 0.8, 'status': 'sleeping'},
            {'pid': 2001, 'name': 'postgresql', 'username': 'postgres', 'cpu_percent': 4.5, 'memory_percent': 6.3, 'status': 'running'},
            {'pid': 2234, 'name': 'ssh', 'username': 'user', 'cpu_percent': 0.1, 'memory_percent': 0.3, 'status': 'sleeping'},
            {'pid': 2456, 'name': 'git', 'username': 'user', 'cpu_percent': 0.8, 'memory_percent': 0.5, 'status': 'running'},
        ]
        
        # Add some variation to CPU usage
        for proc in fake_processes:
            proc['cpu_percent'] += random.uniform(-2, 2)
            proc['cpu_percent'] = max(0, proc['cpu_percent'])
        
        return fake_processes
    
    def get_processes(self) -> List[Dict[str, Any]]:
        """Get current process list."""
        # Simulate slight variations in CPU usage
        for proc in self.processes:
            proc['cpu_percent'] += random.uniform(-1, 1)
            proc['cpu_percent'] = max(0, min(100, proc['cpu_percent']))
        
        return self.processes[:]
    
    def get_cpu_info(self) -> Dict[str, Any]:
        """Get CPU information."""
        cpu_usage_per_core = [random.uniform(10, 80) for _ in range(self.cpu_cores)]
        avg_usage = sum(cpu_usage_per_core) / len(cpu_usage_per_core)
        
        return {
            'cores_physical': 4,
            'cores_logical': self.cpu_cores,
            'frequency_current': 2400.0,
            'frequency_max': 3200.0,
            'usage_per_core': cpu_usage_per_core,
            'usage_average': avg_usage
        }
    
    def get_memory_info(self) -> Dict[str, Any]:
        """Get memory information."""
        used_memory = int(self.total_memory * random.uniform(0.3, 0.7))
        available_memory = self.total_memory - used_memory
        swap_total = int(self.total_memory * 0.5)
        swap_used = int(swap_total * random.uniform(0.1, 0.3))
        
        return {
            'total': self.total_memory,
            'used': used_memory,
            'available': available_memory,
            'free': available_memory,
            'percent': (used_memory / self.total_memory) * 100,
            'swap_total': swap_total,
            'swap_used': swap_used,
            'swap_free': swap_total - swap_used,
            'swap_percent': (swap_used / swap_total) * 100
        }
    
    def get_disk_info(self) -> List[Dict[str, Any]]:
        """Get disk usage information."""
        partitions = [
            {
                'device': '/dev/sda1',
                'mountpoint': '/',
                'total': self.total_disk,
                'used': int(self.total_disk * 0.45),
                'free': int(self.total_disk * 0.55)
            },
            {
                'device': '/dev/sda2', 
                'mountpoint': '/home',
                'total': int(self.total_disk * 0.6),
                'used': int(self.total_disk * 0.25),
                'free': int(self.total_disk * 0.35)
            }
        ]
        
        for partition in partitions:
            partition['percent'] = (partition['used'] / partition['total']) * 100
        
        return partitions
    
    def get_uptime(self) -> float:
        """Get system uptime in seconds."""
        return time.time() - self.boot_time
    
    def get_current_user(self) -> str:
        """Get current username."""
        return "user"


# Global simulation instances
FILESYSTEM = SimulatedFileSystem()
SYSTEM_INFO = SimulatedSystemInfo()


def enable_simulation_mode():
    """Enable simulation mode globally."""
    global SIMULATION_ENABLED
    SIMULATION_ENABLED = True


def disable_simulation_mode():
    """Disable simulation mode globally."""
    global SIMULATION_ENABLED
    SIMULATION_ENABLED = False


# Global flag to enable/disable simulation
SIMULATION_ENABLED = False