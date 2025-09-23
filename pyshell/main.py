#!/usr/bin/env python3
"""
Main entry point for PyShell application.

This module provides the interactive command-line interface for PyShell,
handling user input and dispatching commands to appropriate modules.
"""

import os 
import sys
import shlex #shell like syntax parsing
from typing import List, Dict, Callable, Optional

from pyshell.commands import CommandHandler
from pyshell.system import SystemMonitor
from pyshell.utils import PyShellError, colored_output, setup_logging
from pyshell.simulation import enable_simulation_mode, disable_simulation_mode, FILESYSTEM


class PyShell:
    """Main PyShell application class."""
    
    def __init__(self, simulation_mode: bool = False):
        """Initialize PyShell with command handlers and system monitor."""
        self.simulation_mode = simulation_mode
        
        if simulation_mode:
            enable_simulation_mode()
            self.current_directory = FILESYSTEM.current_directory
            print(colored_output("🎭 Simulation Mode Enabled - Using fake data for safe exploration!", "magenta", bold=True))
        else:
            disable_simulation_mode()
            self.current_directory = os.getcwd()
        
        self.command_handler = CommandHandler() #we use self to access the methods in CommandHandler class
        self.system_monitor = SystemMonitor()
        self.running = True
        
        # Register built-in commands
        self.commands: Dict[str, Callable] = {
            'help': self._show_help,
            'exit': self._exit,
            'quit': self._exit,
            'clear': self._clear,
            'pwd': self._pwd,
            'version': self._version,
            'sim': self._toggle_simulation,  # New command to toggle simulation
            # File/directory commands
            'ls': self.command_handler.list_directory,
            'dir': self.command_handler.list_directory,
            'cd': self._change_directory,
            'mkdir': self.command_handler.make_directory,
            'rmdir': self.command_handler.remove_directory,
            'rm': self.command_handler.remove_file,
            'cp': self.command_handler.copy_file,
            'mv': self.command_handler.move_file,
            'touch': self.command_handler.create_file,
            'cat': self.command_handler.show_file_content,
            'head': self.command_handler.show_file_head,
            'tail': self.command_handler.show_file_tail,
            # System monitoring commands
            'ps': self.system_monitor.list_processes,
            'top': self.system_monitor.show_top_processes,
            'cpu': self.system_monitor.show_cpu_info,
            'memory': self.system_monitor.show_memory_info,
            'disk': self.system_monitor.show_disk_info,
            'uptime': self.system_monitor.show_uptime,
            'whoami': self.system_monitor.show_current_user,
        }
    
    def run(self):
        """Start the interactive shell."""
        mode_indicator = "🎭 SIM" if self.simulation_mode else "🖥️ REAL"
        print(colored_output("Welcome to PyShell!", "green", bold=True))
        print(colored_output(f"Mode: {mode_indicator} | Type 'help' for commands or 'sim' to toggle mode", "cyan"))
        print()
        
        while self.running:
            try:
                # Show prompt
                # shows the terminal name and cwd
                prompt = f"{colored_output('pyshell', 'blue', bold=True)}:{colored_output(self.current_directory, 'yellow')}$ "
                user_input = input(prompt).strip() #takes input and strips start/end whitespace
                
                if not user_input:
                    continue
                
                # Parse command and arguments
                try:
                    args = shlex.split(user_input) #tokenizes the input 
                except ValueError as e:
                    print(colored_output(f"Error parsing command: {e}", "red"))
                    continue
                
                command = args[0].lower()
                command_args = args[1:] if len(args) > 1 else []
                
                # Execute command
                self._execute_command(command, command_args)
                
            except KeyboardInterrupt:
                print(colored_output("\nUse 'exit' to quit PyShell.", "yellow"))
            except EOFError:
                print(colored_output("\nGoodbye!", "green"))
                break
            except Exception as e:
                print(colored_output(f"Unexpected error: {e}", "red"))
    
    def _execute_command(self, command: str, args: List[str]):
        """Execute a command with given arguments."""
        if command in self.commands:
            try:
                self.commands[command](args)
            except PyShellError as e:
                print(colored_output(f"Error: {e}", "red"))
            except Exception as e:
                print(colored_output(f"Command failed: {e}", "red"))
        else:
            print(colored_output(f"Unknown command: {command}. Type 'help' for available commands.", "red"))
    
    def _change_directory(self, args: List[str]):
        """Change current directory."""
        if not args: #if the user types only "cd"
            # Change to home directory
            if self.simulation_mode:
                target = "/home/user"
            else:
                target = os.path.expanduser("~")
        else:
            target = args[0] #if say they type "cd doc" then target=doc
        
        try:
            if self.simulation_mode:
                # Use simulated filesystem
                from pyshell.simulation import FILESYSTEM
                normalized = FILESYSTEM.normalize_path(target)
                if FILESYSTEM.exists(normalized) and FILESYSTEM.is_directory(normalized):
                    self.current_directory = normalized
                    FILESYSTEM.current_directory = normalized
                else:
                    raise PyShellError(f"Directory not found: {target}")
            else:
                # Use real filesystem
                # Expand relative paths
                if not os.path.isabs(target): #checks if the path is absolute(home/sha)
                    target = os.path.join(self.current_directory, target) #then joins it with target(home/sha/doc)
                
                # Normalize path (../ or // )
                target = os.path.normpath(target)
                
                if os.path.isdir(target):
                    self.current_directory = os.path.abspath(target)
                    os.chdir(self.current_directory) #change the actual cwd
                else:
                    raise PyShellError(f"Directory not found: {target}")
        except PermissionError:
            raise PyShellError(f"Permission denied: {target}")
        except Exception as e:
            raise PyShellError(f"Cannot change directory: {e}")
    
    def _pwd(self, args: List[str]):
        """Print current working directory."""
        print(self.current_directory)
    
    def _clear(self, args: List[str]):
        """Clear the terminal screen."""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def _exit(self, args: List[str]):
        """Exit PyShell."""
        print(colored_output("Goodbye!", "green"))
        self.running = False
    
    def _version(self, args: List[str]):
        """Show PyShell version."""
        from pyshell import __version__
        print(f"PyShell version {__version__}")
    
    def _toggle_simulation(self, args: List[str]):
        """Toggle between simulation and real mode."""
        self.simulation_mode = not self.simulation_mode
        
        if self.simulation_mode:
            enable_simulation_mode()
            from pyshell.simulation import FILESYSTEM
            self.current_directory = FILESYSTEM.current_directory
            print(colored_output("🎭 Switched to SIMULATION mode - Using fake data", "magenta", bold=True))
        else:
            disable_simulation_mode()
            self.current_directory = os.getcwd()
            print(colored_output("🖥️ Switched to REAL mode - Using actual OS data", "green", bold=True))
        
        # Reinitialize handlers to pick up the new mode
        self.command_handler = CommandHandler()
        self.system_monitor = SystemMonitor()
    
    def _show_help(self, args: List[str]):
        """Show help information."""
        help_text = """
PyShell - Available Commands:

File/Directory Operations:
  ls, dir [path]        List directory contents
  cd [path]            Change directory
  pwd                  Print current directory
  mkdir <name>         Create directory
  rmdir <name>         Remove directory
  rm <file>            Remove file
  cp <src> <dst>       Copy file
  mv <src> <dst>       Move/rename file
  touch <file>         Create empty file
  cat <file>           Show file contents
  head <file> [n]      Show first n lines of file (default: 10)
  tail <file> [n]      Show last n lines of file (default: 10)

System Monitoring:
  ps                   List running processes
  top [n]              Show top processes (default: 10)
  cpu                  Show CPU information
  memory               Show memory usage
  disk                 Show disk usage
  uptime               Show system uptime
  whoami               Show current user

General:
  help                 Show this help message
  version              Show PyShell version
  sim                  Toggle simulation mode (fake vs real data)
  clear                Clear screen
  exit, quit           Exit PyShell

Use Ctrl+C to interrupt commands or 'exit' to quit.
        """
        print(colored_output(help_text, "cyan"))


def main():
    """Main entry point for PyShell."""
    try:
        setup_logging()
        
        # Check for simulation mode argument
        simulation_mode = '--sim' in sys.argv or '--simulation' in sys.argv
        
        shell = PyShell(simulation_mode=simulation_mode)
        shell.run()
    except KeyboardInterrupt:
        print(colored_output("\nGoodbye!", "green"))
    except Exception as e:
        print(colored_output(f"Failed to start PyShell: {e}", "red"))
        sys.exit(1)


if __name__ == "__main__":
    main()