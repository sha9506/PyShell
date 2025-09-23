"""
File and directory command implementations for PyShell.

This module contains all file system operations such as listing directories,
creating/removing files and directories, copying, moving, and viewing file contents.
"""

import os
import shutil
import stat
import time
from pathlib import Path
from typing import List, Optional

from pyshell.utils import PyShellError, colored_output, format_size, format_timestamp

# Import simulation support
try:
    from pyshell.simulation import SIMULATION_ENABLED, FILESYSTEM
except ImportError:
    SIMULATION_ENABLED = False
    FILESYSTEM = None


class CommandHandler:
    """Handler for file and directory commands."""
    
    def __init__(self):
        """Initialize command handler."""
        pass
    
    def list_directory(self, args: List[str]):
        """List directory contents (ls/dir command)."""
        path = args[0] if args else "."
        show_hidden = "-a" in args or "--all" in args
        long_format = "-l" in args or "--long" in args
        
        try:
            if SIMULATION_ENABLED and FILESYSTEM:
                self._list_directory_simulated(path, show_hidden, long_format)
            else:
                self._list_directory_real(path, show_hidden, long_format)
        except Exception as e:
            if isinstance(e, PyShellError):
                raise
            raise PyShellError(f"Failed to list directory: {e}")
    
    def _list_directory_real(self, path: str, show_hidden: bool, long_format: bool):
        """List directory using real filesystem."""
        target_path = Path(path).resolve()
        if not target_path.exists():
            raise PyShellError(f"Path does not exist: {path}")
        
        if target_path.is_file():
            # Show single file info
            self._show_file_info_real(target_path, long_format)
            return
        
        # List directory contents
        items = []
        try:
            for item in target_path.iterdir():
                if not show_hidden and item.name.startswith('.'):
                    continue
                items.append(item)
        except PermissionError:
            raise PyShellError(f"Permission denied: {path}")
        
        # Sort items: directories first, then files
        items.sort(key=lambda x: (not x.is_dir(), x.name.lower()))
        
        if long_format:
            self._list_long_format_real(items)
        else:
            self._list_simple_format_real(items)
    
    def _list_directory_simulated(self, path: str, show_hidden: bool, long_format: bool):
        """List directory using simulated filesystem."""
        try:
            if not FILESYSTEM.exists(path):
                raise PyShellError(f"Path does not exist: {path}")
            
            if FILESYSTEM.is_file(path):
                # Show single file info
                info = FILESYSTEM.get_file_info(path)
                self._show_file_info_simulated(info, long_format)
                return
            
            if not FILESYSTEM.is_directory(path):
                raise PyShellError(f"Not a directory: {path}")
            
            # List directory contents
            contents = FILESYSTEM.list_directory(path)
            
            if not show_hidden:
                contents = [item for item in contents if not item.startswith('.')]
            
            if not contents:
                return
            
            # Get info for each item and sort
            items_info = []
            for item_name in contents:
                item_path = os.path.join(path, item_name) if path != '/' else f'/{item_name}'
                try:
                    info = FILESYSTEM.get_file_info(item_path)
                    info['name'] = item_name
                    items_info.append(info)
                except:
                    continue  # Skip items we can't access
            
            # Sort: directories first, then files
            items_info.sort(key=lambda x: (x['type'] != 'directory', x['name'].lower()))
            
            if long_format:
                self._list_long_format_simulated(items_info)
            else:
                self._list_simple_format_simulated(items_info)
                
        except FileNotFoundError:
            raise PyShellError(f"Directory not found: {path}")
        except NotADirectoryError:
            raise PyShellError(f"Not a directory: {path}")
        except Exception as e:
            raise PyShellError(f"Failed to list directory: {e}")
    
    def _list_simple_format(self, items: List[Path]):
        """Display items in simple format (real filesystem)."""
        self._list_simple_format_real(items)
    
    def _list_simple_format_real(self, items: List[Path]):
        """Display items in simple format."""
        if not items:
            return
        
        # Calculate column width for alignment
        max_width = max(len(item.name) for item in items) + 2
        terminal_width = shutil.get_terminal_size().columns
        cols = max(1, terminal_width // max_width)
        
        for i, item in enumerate(items):
            if item.is_dir():
                name = colored_output(item.name + "/", "blue", bold=True)
            elif item.is_symlink():
                name = colored_output(item.name, "cyan")
            elif os.access(item, os.X_OK):
                name = colored_output(item.name, "green")
            else:
                name = item.name
            
            print(f"{name:<{max_width}}", end="")
            
            if (i + 1) % cols == 0 or i == len(items) - 1:
                print()
    
    def _list_simple_format_simulated(self, items_info: List[dict]):
        """Display items in simple format for simulated filesystem."""
        if not items_info:
            return
        
        # Calculate column width for alignment
        max_width = max(len(item['name']) for item in items_info) + 2
        terminal_width = shutil.get_terminal_size().columns
        cols = max(1, terminal_width // max_width)
        
        for i, item in enumerate(items_info):
            if item['type'] == 'directory':
                name = colored_output(item['name'] + "/", "blue", bold=True)
            else:
                # Check if executable (simplified check)
                if item['permissions'].startswith('-rwx'):
                    name = colored_output(item['name'], "green")
                else:
                    name = item['name']
            
            print(f"{name:<{max_width}}", end="")
            
            if (i + 1) % cols == 0 or i == len(items_info) - 1:
                print()
    
    def _list_long_format(self, items: List[Path]):
        """Display items in long format (real filesystem)."""
        self._list_long_format_real(items)
    
    def _list_long_format_real(self, items: List[Path]):
        """Display items in long format."""
        for item in items:
            self._show_file_info_real(item, True)
    
    def _list_long_format_simulated(self, items_info: List[dict]):
        """Display items in long format for simulated filesystem."""
        for item in items_info:
            self._show_file_info_simulated(item, True)
    
    def _show_file_info(self, path: Path, long_format: bool = False):
        """Show detailed file information (real filesystem)."""
        self._show_file_info_real(path, long_format)
    
    def _show_file_info_real(self, path: Path, long_format: bool = False):
        """Show detailed file information."""
        try:
            stat_info = path.stat()
            
            if long_format:
                # Permissions
                perms = stat.filemode(stat_info.st_mode)
                
                # Links count
                links = stat_info.st_nlink
                
                # Size
                size = format_size(stat_info.st_size)
                
                # Modification time
                mtime = format_timestamp(stat_info.st_mtime)
                
                # File name with color
                if path.is_dir():
                    name = colored_output(path.name + "/", "blue", bold=True)
                elif path.is_symlink():
                    name = colored_output(path.name, "cyan")
                elif os.access(path, os.X_OK):
                    name = colored_output(path.name, "green")
                else:
                    name = path.name
                
                print(f"{perms} {links:>3} {size:>8} {mtime} {name}")
            else:
                print(path.name)
                
        except Exception as e:
            print(colored_output(f"Error reading {path.name}: {e}", "red"))
    
    def _show_file_info_simulated(self, item_info: dict, long_format: bool = False):
        """Show detailed file information for simulated filesystem."""
        try:
            if long_format:
                # Permissions
                perms = item_info['permissions']
                
                # Links count (fake)
                links = 1
                
                # Size
                size = format_size(item_info['size'])
                
                # Modification time
                mtime = format_timestamp(item_info['modified'])
                
                # File name with color
                name = item_info['name']
                if item_info['type'] == 'directory':
                    name = colored_output(name + "/", "blue", bold=True)
                elif item_info['permissions'].startswith('-rwx'):
                    name = colored_output(name, "green")
                
                print(f"{perms} {links:>3} {size:>8} {mtime} {name}")
            else:
                print(item_info['name'])
                
        except Exception as e:
            print(colored_output(f"Error reading {item_info.get('name', 'unknown')}: {e}", "red"))
    
    def make_directory(self, args: List[str]):
        """Create directory (mkdir command)."""
        if not args:
            raise PyShellError("mkdir: missing directory name")
        
        create_parents = "-p" in args or "--parents" in args
        dirs_to_create = [arg for arg in args if not arg.startswith('-')]
        
        if not dirs_to_create:
            raise PyShellError("mkdir: missing directory name")
        
        for dir_name in dirs_to_create:
            try:
                path = Path(dir_name)
                if create_parents:
                    path.mkdir(parents=True, exist_ok=True)
                else:
                    path.mkdir(exist_ok=False)
                print(colored_output(f"Created directory: {dir_name}", "green"))
            except FileExistsError:
                raise PyShellError(f"Directory already exists: {dir_name}")
            except PermissionError:
                raise PyShellError(f"Permission denied: {dir_name}")
            except Exception as e:
                raise PyShellError(f"Failed to create directory {dir_name}: {e}")
    
    def remove_directory(self, args: List[str]):
        """Remove directory (rmdir command)."""
        if not args:
            raise PyShellError("rmdir: missing directory name")
        
        for dir_name in args:
            try:
                path = Path(dir_name)
                if not path.exists():
                    raise PyShellError(f"Directory not found: {dir_name}")
                if not path.is_dir():
                    raise PyShellError(f"Not a directory: {dir_name}")
                
                path.rmdir()  # Only removes empty directories
                print(colored_output(f"Removed directory: {dir_name}", "green"))
            except OSError as e:
                if e.errno == 39:  # Directory not empty
                    raise PyShellError(f"Directory not empty: {dir_name}")
                raise PyShellError(f"Failed to remove directory {dir_name}: {e}")
            except Exception as e:
                raise PyShellError(f"Failed to remove directory {dir_name}: {e}")
    
    def remove_file(self, args: List[str]):
        """Remove file (rm command)."""
        if not args:
            raise PyShellError("rm: missing file name")
        
        recursive = "-r" in args or "--recursive" in args
        force = "-f" in args or "--force" in args
        files_to_remove = [arg for arg in args if not arg.startswith('-')]
        
        if not files_to_remove:
            raise PyShellError("rm: missing file name")
        
        for file_name in files_to_remove:
            try:
                path = Path(file_name)
                if not path.exists():
                    if not force:
                        raise PyShellError(f"File not found: {file_name}")
                    continue
                
                if path.is_dir() and not recursive:
                    raise PyShellError(f"Is a directory (use -r for recursive): {file_name}")
                
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink()
                
                print(colored_output(f"Removed: {file_name}", "green"))
            except PermissionError:
                if not force:
                    raise PyShellError(f"Permission denied: {file_name}")
            except Exception as e:
                if not force:
                    raise PyShellError(f"Failed to remove {file_name}: {e}")
    
    def copy_file(self, args: List[str]):
        """Copy file (cp command)."""
        if len(args) < 2:
            raise PyShellError("cp: missing source or destination")
        
        recursive = "-r" in args or "--recursive" in args
        sources = [arg for arg in args[:-1] if not arg.startswith('-')]
        destination = args[-1]
        
        if not sources:
            raise PyShellError("cp: missing source file")
        
        dest_path = Path(destination)
        
        for source in sources:
            try:
                src_path = Path(source)
                if not src_path.exists():
                    raise PyShellError(f"Source not found: {source}")
                
                # Determine target path
                if dest_path.is_dir():
                    target = dest_path / src_path.name
                else:
                    target = dest_path
                
                if src_path.is_dir():
                    if not recursive:
                        raise PyShellError(f"Is a directory (use -r for recursive): {source}")
                    shutil.copytree(src_path, target, dirs_exist_ok=True)
                else:
                    shutil.copy2(src_path, target)
                
                print(colored_output(f"Copied {source} to {target}", "green"))
            except Exception as e:
                raise PyShellError(f"Failed to copy {source}: {e}")
    
    def move_file(self, args: List[str]):
        """Move/rename file (mv command)."""
        if len(args) < 2:
            raise PyShellError("mv: missing source or destination")
        
        sources = args[:-1]
        destination = args[-1]
        dest_path = Path(destination)
        
        for source in sources:
            try:
                src_path = Path(source)
                if not src_path.exists():
                    raise PyShellError(f"Source not found: {source}")
                
                # Determine target path
                if dest_path.is_dir():
                    target = dest_path / src_path.name
                else:
                    target = dest_path
                
                shutil.move(str(src_path), str(target))
                print(colored_output(f"Moved {source} to {target}", "green"))
            except Exception as e:
                raise PyShellError(f"Failed to move {source}: {e}")
    
    def create_file(self, args: List[str]):
        """Create empty file (touch command)."""
        if not args:
            raise PyShellError("touch: missing file name")
        
        for file_name in args:
            try:
                path = Path(file_name)
                path.touch()
                print(colored_output(f"Created file: {file_name}", "green"))
            except Exception as e:
                raise PyShellError(f"Failed to create file {file_name}: {e}")
    
    def show_file_content(self, args: List[str]):
        """Show file contents (cat command)."""
        if not args:
            raise PyShellError("cat: missing file name")
        
        for file_name in args:
            try:
                if SIMULATION_ENABLED and FILESYSTEM:
                    # Use simulated filesystem
                    if not FILESYSTEM.exists(file_name):
                        raise PyShellError(f"File not found: {file_name}")
                    if FILESYSTEM.is_directory(file_name):
                        raise PyShellError(f"Is a directory: {file_name}")
                    
                    content = FILESYSTEM.read_file(file_name)
                    print(content, end='')
                else:
                    # Use real filesystem
                    path = Path(file_name)
                    if not path.exists():
                        raise PyShellError(f"File not found: {file_name}")
                    if path.is_dir():
                        raise PyShellError(f"Is a directory: {file_name}")
                    
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        print(content, end='')
            except UnicodeDecodeError:
                raise PyShellError(f"Cannot read binary file: {file_name}")
            except Exception as e:
                raise PyShellError(f"Failed to read file {file_name}: {e}")
    
    def show_file_head(self, args: List[str]):
        """Show first lines of file (head command)."""
        if not args:
            raise PyShellError("head: missing file name")
        
        lines = 10  # default
        file_args = []
        
        # Parse arguments
        i = 0
        while i < len(args):
            if args[i] == '-n' and i + 1 < len(args):
                try:
                    lines = int(args[i + 1])
                    i += 2
                except ValueError:
                    raise PyShellError(f"head: invalid number of lines: {args[i + 1]}")
            elif args[i].startswith('-') and args[i][1:].isdigit():
                lines = int(args[i][1:])
                i += 1
            else:
                file_args.append(args[i])
                i += 1
        
        if not file_args:
            raise PyShellError("head: missing file name")
        
        for file_name in file_args:
            try:
                path = Path(file_name)
                if not path.exists():
                    raise PyShellError(f"File not found: {file_name}")
                if path.is_dir():
                    raise PyShellError(f"Is a directory: {file_name}")
                
                with open(path, 'r', encoding='utf-8') as f:
                    for i, line in enumerate(f):
                        if i >= lines:
                            break
                        print(line, end='')
            except UnicodeDecodeError:
                raise PyShellError(f"Cannot read binary file: {file_name}")
            except Exception as e:
                raise PyShellError(f"Failed to read file {file_name}: {e}")
    
    def show_file_tail(self, args: List[str]):
        """Show last lines of file (tail command)."""
        if not args:
            raise PyShellError("tail: missing file name")
        
        lines = 10  # default
        file_args = []
        
        # Parse arguments (similar to head)
        i = 0
        while i < len(args):
            if args[i] == '-n' and i + 1 < len(args):
                try:
                    lines = int(args[i + 1])
                    i += 2
                except ValueError:
                    raise PyShellError(f"tail: invalid number of lines: {args[i + 1]}")
            elif args[i].startswith('-') and args[i][1:].isdigit():
                lines = int(args[i][1:])
                i += 1
            else:
                file_args.append(args[i])
                i += 1
        
        if not file_args:
            raise PyShellError("tail: missing file name")
        
        for file_name in file_args:
            try:
                path = Path(file_name)
                if not path.exists():
                    raise PyShellError(f"File not found: {file_name}")
                if path.is_dir():
                    raise PyShellError(f"Is a directory: {file_name}")
                
                with open(path, 'r', encoding='utf-8') as f:
                    all_lines = f.readlines()
                    tail_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
                    for line in tail_lines:
                        print(line, end='')
            except UnicodeDecodeError:
                raise PyShellError(f"Cannot read binary file: {file_name}")
            except Exception as e:
                raise PyShellError(f"Failed to read file {file_name}: {e}")