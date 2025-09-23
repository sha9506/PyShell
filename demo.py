#!/usr/bin/env python3
"""
PyShell Simulation Demo

This script demonstrates PyShell's simulation mode where you can safely
explore a fake filesystem and system without affecting your real OS.
"""

import subprocess
import sys
import time

def demo_commands():
    """List of commands to demonstrate simulation mode."""
    return [
        ("pwd", "Show current directory"),
        ("ls", "List files in current directory"),
        ("ls -l", "List files with details"),
        ("cat readme.txt", "Read the welcome file"),
        ("cd documents", "Change to documents folder"),
        ("ls", "List documents"),
        ("cat notes.txt", "Read meeting notes"),
        ("cd ..", "Go back to parent directory"),
        ("mkdir new_project", "Create a new directory"),
        ("ls", "See the new directory"),
        ("ps", "List running processes"),
        ("cpu", "Show CPU information"),
        ("memory", "Show memory usage"),
        ("sim", "Toggle back to real mode"),
        ("pwd", "Show real current directory"),
        ("exit", "Exit PyShell")
    ]

def print_header():
    """Print demo header."""
    print("=" * 70)
    print("🎭 PyShell Simulation Mode Demo")
    print("=" * 70)
    print()
    print("This demo shows PyShell running in simulation mode.")
    print("All file operations and system commands use FAKE data!")
    print("Your real filesystem and system are completely safe.")
    print()
    print("Available demo commands:")
    print("-" * 30)
    
    for i, (cmd, desc) in enumerate(demo_commands(), 1):
        print(f"{i:2}. {cmd:<20} - {desc}")
    
    print()
    print("You can also type any PyShell command manually.")
    print("Type 'exit' to quit the demo.")
    print("=" * 70)
    print()

def run_interactive_demo():
    """Run an interactive demo."""
    print_header()
    
    print("Starting PyShell in simulation mode...")
    print("(You can now type commands or follow the numbered demo sequence)")
    print()
    
    # Start PyShell in simulation mode
    try:
        subprocess.run([sys.executable, "-m", "pyshell", "--sim"], check=True)
    except KeyboardInterrupt:
        print("\nDemo interrupted by user.")
    except subprocess.CalledProcessError as e:
        print(f"Error running PyShell: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")

def run_automated_demo():
    """Run an automated demo (future enhancement)."""
    print("Automated demo not yet implemented.")
    print("Please run the interactive demo instead.")

if __name__ == "__main__":
    print()
    print("PyShell Simulation Demo")
    print("Choose demo mode:")
    print("1. Interactive demo (recommended)")
    print("2. Automated demo (coming soon)")
    print()
    
    while True:
        try:
            choice = input("Enter choice (1-2) or 'q' to quit: ").strip()
            
            if choice.lower() in ['q', 'quit', 'exit']:
                print("Goodbye!")
                break
            elif choice == '1':
                run_interactive_demo()
                break
            elif choice == '2':
                run_automated_demo()
                break
            else:
                print("Invalid choice. Please enter 1, 2, or 'q'.")
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except EOFError:
            print("\nGoodbye!")
            break