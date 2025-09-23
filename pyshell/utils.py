"""
Utility functions and helper classes for PyShell.

This module contains common utilities, error handling, formatting functions,
and other shared functionality used throughout the PyShell application.
"""

import logging
import os
import sys
import time
from datetime import datetime
from typing import Optional, Any

try:
    from colorama import init, Fore, Back, Style
    init(autoreset=True)  # Auto-reset colors after each print
    COLORAMA_AVAILABLE = True
except ImportError:
    COLORAMA_AVAILABLE = False


class PyShellError(Exception):
    """Custom exception class for PyShell errors."""
    pass


def colored_output(text: str, color: str = "white", bold: bool = False, background: str = None) -> str:
    """
    Return colored text if colorama is available, otherwise return plain text.
    
    Args:
        text: Text to colorize
        color: Text color (red, green, blue, yellow, cyan, magenta, white, black)
        bold: Whether to make text bold
        background: Background color (same options as color)
    
    Returns:
        Colored text string or plain text if colorama not available
    """
    if not COLORAMA_AVAILABLE:
        return text
    
    # Color mapping
    color_map = {
        'red': Fore.RED,
        'green': Fore.GREEN,
        'blue': Fore.BLUE,
        'yellow': Fore.YELLOW,
        'cyan': Fore.CYAN,
        'magenta': Fore.MAGENTA,
        'white': Fore.WHITE,
        'black': Fore.BLACK,
        'reset': Fore.RESET,
    }
    
    background_map = {
        'red': Back.RED,
        'green': Back.GREEN,
        'blue': Back.BLUE,
        'yellow': Back.YELLOW,
        'cyan': Back.CYAN,
        'magenta': Back.MAGENTA,
        'white': Back.WHITE,
        'black': Back.BLACK,
    }
    
    # Build color string
    color_str = ""
    
    if bold:
        color_str += Style.BRIGHT
    
    if color.lower() in color_map:
        color_str += color_map[color.lower()]
    
    if background and background.lower() in background_map:
        color_str += background_map[background.lower()]
    
    return f"{color_str}{text}{Style.RESET_ALL}"


def format_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size_bytes: Size in bytes
    
    Returns:
        Formatted size string (e.g., "1.2 MB", "345 KB")
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB", "PB"]
    i = 0
    size = float(size_bytes)
    
    while size >= 1024.0 and i < len(size_names) - 1:
        size /= 1024.0
        i += 1
    
    if i == 0:
        return f"{int(size)} {size_names[i]}"
    else:
        return f"{size:.1f} {size_names[i]}"


def format_timestamp(timestamp: float, format_str: str = "%Y-%m-%d %H:%M") -> str:
    """
    Format Unix timestamp to human-readable string.
    
    Args:
        timestamp: Unix timestamp
        format_str: datetime format string
    
    Returns:
        Formatted timestamp string
    """
    try:
        dt = datetime.fromtimestamp(timestamp)
        return dt.strftime(format_str)
    except (ValueError, OSError):
        return "Unknown"


def format_duration(seconds: float) -> str:
    """
    Format duration in seconds to human-readable string.
    
    Args:
        seconds: Duration in seconds
    
    Returns:
        Formatted duration string (e.g., "2h 30m", "45s")
    """
    if seconds < 60:
        return f"{int(seconds)}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        remaining_seconds = int(seconds % 60)
        if remaining_seconds > 0:
            return f"{minutes}m {remaining_seconds}s"
        return f"{minutes}m"
    elif seconds < 86400:
        hours = int(seconds // 3600)
        remaining_minutes = int((seconds % 3600) // 60)
        if remaining_minutes > 0:
            return f"{hours}h {remaining_minutes}m"
        return f"{hours}h"
    else:
        days = int(seconds // 86400)
        remaining_hours = int((seconds % 86400) // 3600)
        if remaining_hours > 0:
            return f"{days}d {remaining_hours}h"
        return f"{days}d"


def safe_int(value: Any, default: int = 0) -> int:
    """
    Safely convert value to integer.
    
    Args:
        value: Value to convert
        default: Default value if conversion fails
    
    Returns:
        Integer value or default
    """
    try:
        return int(value)
    except (ValueError, TypeError):
        return default


def safe_float(value: Any, default: float = 0.0) -> float:
    """
    Safely convert value to float.
    
    Args:
        value: Value to convert
        default: Default value if conversion fails
    
    Returns:
        Float value or default
    """
    try:
        return float(value)
    except (ValueError, TypeError):
        return default


def get_terminal_size() -> tuple[int, int]:
    """
    Get terminal size (width, height).
    
    Returns:
        Tuple of (width, height), defaults to (80, 24) if unable to determine
    """
    try:
        import shutil
        size = shutil.get_terminal_size()
        return (size.columns, size.lines)
    except:
        return (80, 24)  # Default size


def is_admin() -> bool:
    """
    Check if the current process has administrator/root privileges.
    
    Returns:
        True if running with elevated privileges, False otherwise
    """
    try:
        if os.name == 'nt':  # Windows
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin()
        else:  # Unix-like
            return os.geteuid() == 0
    except:
        return False


def get_platform_info() -> dict:
    """
    Get platform information.
    
    Returns:
        Dictionary with platform details
    """
    import platform
    
    info = {
        'system': platform.system(),
        'release': platform.release(),
        'version': platform.version(),
        'machine': platform.machine(),
        'processor': platform.processor(),
        'python_version': platform.python_version(),
        'python_implementation': platform.python_implementation(),
    }
    
    return info


def setup_logging(level: str = "WARNING", log_file: Optional[str] = None):
    """
    Setup logging configuration for PyShell.
    
    Args:
        level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional log file path
    """
    numeric_level = getattr(logging, level.upper(), logging.WARNING)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Setup handlers
    handlers = []
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(numeric_level)
    handlers.append(console_handler)
    
    # File handler (if specified)
    if log_file:
        try:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            file_handler.setLevel(numeric_level)
            handlers.append(file_handler)
        except Exception as e:
            print(colored_output(f"Warning: Could not setup log file {log_file}: {e}", "yellow"))
    
    # Configure root logger
    logging.basicConfig(
        level=numeric_level,
        handlers=handlers,
        force=True  # Override any existing configuration
    )
    
    # Set logger for pyshell
    logger = logging.getLogger('pyshell')
    logger.setLevel(numeric_level)


def print_error(message: str):
    """Print error message in red color."""
    print(colored_output(f"Error: {message}", "red"))


def print_warning(message: str):
    """Print warning message in yellow color."""
    print(colored_output(f"Warning: {message}", "yellow"))


def print_success(message: str):
    """Print success message in green color."""
    print(colored_output(message, "green"))


def print_info(message: str):
    """Print info message in cyan color."""
    print(colored_output(message, "cyan"))


def confirm_action(message: str, default: bool = False) -> bool:
    """
    Ask for user confirmation.
    
    Args:
        message: Confirmation message
        default: Default response if user just presses Enter
    
    Returns:
        True if user confirms, False otherwise
    """
    default_text = "Y/n" if default else "y/N"
    response = input(f"{message} [{default_text}]: ").strip().lower()
    
    if not response:
        return default
    
    return response in ['y', 'yes', 'true', '1']


def truncate_string(text: str, max_length: int, suffix: str = "...") -> str:
    """
    Truncate string to maximum length, adding suffix if truncated.
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
    
    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def validate_path(path: str) -> bool:
    """
    Validate if a path string is valid (not necessarily existing).
    
    Args:
        path: Path to validate
    
    Returns:
        True if path is valid, False otherwise
    """
    try:
        # Check for invalid characters (Windows)
        if os.name == 'nt':
            invalid_chars = '<>:"|?*'
            if any(char in path for char in invalid_chars):
                return False
        
        # Check if path is not empty and not just whitespace
        if not path or not path.strip():
            return False
        
        # Basic validation - try to normalize the path
        os.path.normpath(path)
        return True
    except:
        return False


# Performance timing decorator
def timing_decorator(func):
    """Decorator to measure function execution time."""
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        
        execution_time = end_time - start_time
        print_info(f"Execution time: {execution_time:.3f} seconds")
        
        return result
    return wrapper