# PyShell

A Python-based shell application for file system operations and system monitoring.

## Features

- File and directory operations (ls, cd, mkdir, rm, etc.)
- System monitoring (CPU, memory, processes)
- Cross-platform compatibility
- Interactive command-line interface
- Built-in system utilities

## Installation

1. Clone the repository:
```bash
git clone https://github.com/sha9506/PyShell.git
cd PyShell
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Optional: Install as a package:
```bash
pip install -e .
```

## Usage

### Basic Usage
```bash
# Normal mode (uses real filesystem and system data)
python -m pyshell

# Simulation mode (uses fake data for safe exploration)
python -m pyshell --sim
```

### Simulation Mode 🎭
PyShell includes a **simulation mode** that uses completely fake data for:
- File system operations (fake directories and files)
- System monitoring (fake processes, CPU, memory data)
- Safe exploration without affecting your real system

Perfect for:
- Learning and experimentation
- Demonstrations and tutorials
- Testing PyShell features safely

```bash
# Start in simulation mode
python -m pyshell --simulation

# Or toggle mode while running
pyshell:/home/user$ sim
🖥️ Switched to REAL mode - Using actual OS data
pyshell:C:\real\directory$ sim  
🎭 Switched to SIMULATION mode - Using fake data
```

### Demo
Run the interactive demo to see simulation mode in action:
```bash
python demo.py
```

### Available Commands
- **File Operations**: `ls`, `cd`, `mkdir`, `rm`, `cp`, `mv`
- **System Monitoring**: `ps`, `top`, `cpu`, `memory`, `disk`
- **Utilities**: `help`, `exit`, `clear`

### Examples
```bash
pyshell> ls
pyshell> cd /path/to/directory
pyshell> mkdir new_folder
pyshell> cpu
pyshell> memory
```

## Development

### Project Structure
```
PyShell/
├── README.md
├── requirements.txt
├── setup.py
├── .gitignore
├── pyshell/
│   ├── __init__.py
│   ├── main.py              # Entry point
│   ├── commands.py          # File/directory commands
│   ├── system.py            # System monitoring
│   └── utils.py             # Helper functions
├── tests/
│   ├── __init__.py
│   ├── test_commands.py
│   └── test_system.py
└── docs/
    ├── design.md
    └── roadmap.md
```

### Running Tests
```bash
python -m pytest tests/ -v
```

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## Requirements
- Python 3.7+
- psutil (for system monitoring)
- Additional dependencies listed in requirements.txt

## License

MIT License

## Roadmap
- Web interface
- AI-driven command suggestions
- Plugin system
- Remote system monitoring
- Configuration file support
