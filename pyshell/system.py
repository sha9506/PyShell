"""
System monitoring functionality for PyShell.

This module provides system information commands such as process listing,
CPU/memory monitoring, disk usage, and other system utilities.
"""

import os
import platform
import time
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

from pyshell.utils import PyShellError, colored_output, format_size, format_timestamp

# Import simulation support
try:
    from pyshell.simulation import SIMULATION_ENABLED, SYSTEM_INFO
except ImportError:
    SIMULATION_ENABLED = False
    SYSTEM_INFO = None


class SystemMonitor:
    """Handler for system monitoring commands."""
    
    def __init__(self):
        """Initialize system monitor."""
        if not PSUTIL_AVAILABLE:
            print(colored_output("Warning: psutil not available. Some system commands may not work.", "yellow"))
    
    def _require_psutil(self):
        """Check if psutil is available."""
        if not PSUTIL_AVAILABLE:
            raise PyShellError("This command requires 'psutil' package. Install it with: pip install psutil")
    
    def list_processes(self, args: List[str]):
        """List running processes (ps command)."""
        if SIMULATION_ENABLED and SYSTEM_INFO:
            self._list_processes_simulated(args)
        else:
            self._list_processes_real(args)
    
    def _list_processes_real(self, args: List[str]):
        """List real processes using psutil."""
        self._require_psutil()
        
        show_all = "-a" in args or "--all" in args
        show_details = "-l" in args or "--long" in args
        
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent', 'status']):
                try:
                    proc_info = proc.info
                    if not show_all and proc_info['username'] != os.getlogin():
                        continue
                    processes.append(proc_info)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
            
            # Sort by PID
            processes.sort(key=lambda x: x['pid'])
            
            if show_details:
                print(f"{'PID':>8} {'USER':<12} {'CPU%':>6} {'MEM%':>6} {'STATUS':<10} {'NAME'}")
                print("-" * 60)
                for proc in processes:
                    print(f"{proc['pid']:>8} {proc['username']:<12} "
                          f"{proc['cpu_percent']:>5.1f}% {proc['memory_percent']:>5.1f}% "
                          f"{proc['status']:<10} {proc['name']}")
            else:
                print(f"{'PID':>8} {'NAME'}")
                print("-" * 30)
                for proc in processes:
                    print(f"{proc['pid']:>8} {proc['name']}")
                    
        except Exception as e:
            raise PyShellError(f"Failed to list processes: {e}")
    
    def _list_processes_simulated(self, args: List[str]):
        """List simulated processes."""
        show_all = "-a" in args or "--all" in args
        show_details = "-l" in args or "--long" in args
        
        try:
            processes = SYSTEM_INFO.get_processes()
            
            if not show_all:
                # Filter to current user processes
                processes = [p for p in processes if p['username'] == 'user']
            
            # Sort by PID
            processes.sort(key=lambda x: x['pid'])
            
            if show_details:
                print(f"{'PID':>8} {'USER':<12} {'CPU%':>6} {'MEM%':>6} {'STATUS':<10} {'NAME'}")
                print("-" * 60)
                for proc in processes:
                    print(f"{proc['pid']:>8} {proc['username']:<12} "
                          f"{proc['cpu_percent']:>5.1f}% {proc['memory_percent']:>5.1f}% "
                          f"{proc['status']:<10} {proc['name']}")
            else:
                print(f"{'PID':>8} {'NAME'}")
                print("-" * 30)
                for proc in processes:
                    print(f"{proc['pid']:>8} {proc['name']}")
                    
        except Exception as e:
            raise PyShellError(f"Failed to list processes: {e}")
    
    def show_top_processes(self, args: List[str]):
        """Show top processes by CPU usage (top command)."""
        self._require_psutil()
        
        count = 10  # default
        if args and args[0].isdigit():
            count = int(args[0])
        
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent']):
                try:
                    proc.cpu_percent()  # First call to initialize
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
            
            # Wait a bit for CPU measurement
            time.sleep(0.1)
            
            for proc in psutil.process_iter(['pid', 'name', 'username', 'cpu_percent', 'memory_percent']):
                try:
                    proc_info = proc.info
                    proc_info['cpu_percent'] = proc.cpu_percent()
                    processes.append(proc_info)
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
            
            # Sort by CPU usage
            processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
            
            print(colored_output(f"Top {count} processes by CPU usage:", "green", bold=True))
            print(f"{'PID':>8} {'USER':<12} {'CPU%':>6} {'MEM%':>6} {'NAME'}")
            print("-" * 50)
            
            for i, proc in enumerate(processes[:count]):
                cpu_color = "red" if proc['cpu_percent'] > 50 else "yellow" if proc['cpu_percent'] > 20 else "white"
                cpu_str = colored_output(f"{proc['cpu_percent']:>5.1f}%", cpu_color)
                
                mem_color = "red" if proc['memory_percent'] > 50 else "yellow" if proc['memory_percent'] > 20 else "white"
                mem_str = colored_output(f"{proc['memory_percent']:>5.1f}%", mem_color)
                
                print(f"{proc['pid']:>8} {proc['username']:<12} {cpu_str} {mem_str} {proc['name']}")
                
        except Exception as e:
            raise PyShellError(f"Failed to get top processes: {e}")
    
    def show_cpu_info(self, args: List[str]):
        """Show CPU information (cpu command)."""
        if SIMULATION_ENABLED and SYSTEM_INFO:
            self._show_cpu_info_simulated(args)
        else:
            self._show_cpu_info_real(args)
    
    def _show_cpu_info_real(self, args: List[str]):
        """Show real CPU information using psutil."""
        self._require_psutil()
        
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1, percpu=True)
            cpu_avg = sum(cpu_percent) / len(cpu_percent)
            
            # CPU info
            cpu_count_logical = psutil.cpu_count(logical=True)
            cpu_count_physical = psutil.cpu_count(logical=False)
            
            # CPU frequency
            cpu_freq = psutil.cpu_freq()
            
            print(colored_output("CPU Information:", "green", bold=True))
            print(f"Physical cores: {cpu_count_physical}")
            print(f"Logical cores: {cpu_count_logical}")
            print(f"Average usage: {colored_output(f'{cpu_avg:.1f}%', 'yellow')}")
            
            if cpu_freq:
                print(f"Frequency: {cpu_freq.current:.0f} MHz (max: {cpu_freq.max:.0f} MHz)")
            
            print(f"\nPer-core usage:")
            for i, percent in enumerate(cpu_percent):
                color = "red" if percent > 80 else "yellow" if percent > 50 else "green"
                usage_str = colored_output(f"{percent:5.1f}%", color)
                print(f"  Core {i}: {usage_str}")
                
        except Exception as e:
            raise PyShellError(f"Failed to get CPU information: {e}")
    
    def _show_cpu_info_simulated(self, args: List[str]):
        """Show simulated CPU information."""
        try:
            cpu_info = SYSTEM_INFO.get_cpu_info()
            
            print(colored_output("CPU Information:", "green", bold=True))
            print(f"Physical cores: {cpu_info['cores_physical']}")
            print(f"Logical cores: {cpu_info['cores_logical']}")
            print(f"Average usage: {colored_output(f'{cpu_info['usage_average']:.1f}%', 'yellow')}")
            print(f"Frequency: {cpu_info['frequency_current']:.0f} MHz (max: {cpu_info['frequency_max']:.0f} MHz)")
            
            print(f"\nPer-core usage:")
            for i, percent in enumerate(cpu_info['usage_per_core']):
                color = "red" if percent > 80 else "yellow" if percent > 50 else "green"
                usage_str = colored_output(f"{percent:5.1f}%", color)
                print(f"  Core {i}: {usage_str}")
                
        except Exception as e:
            raise PyShellError(f"Failed to get CPU information: {e}")
    
    def show_memory_info(self, args: List[str]):
        """Show memory information (memory command)."""
        self._require_psutil()
        
        try:
            # Virtual memory
            memory = psutil.virtual_memory()
            
            # Swap memory
            swap = psutil.swap_memory()
            
            print(colored_output("Memory Information:", "green", bold=True))
            print(f"Total: {format_size(memory.total)}")
            print(f"Available: {format_size(memory.available)}")
            print(f"Used: {format_size(memory.used)} ({colored_output(f'{memory.percent:.1f}%', 'yellow')})")
            print(f"Free: {format_size(memory.free)}")
            
            if hasattr(memory, 'buffers'):
                print(f"Buffers: {format_size(memory.buffers)}")
            if hasattr(memory, 'cached'):
                print(f"Cached: {format_size(memory.cached)}")
            
            print(f"\nSwap Information:")
            print(f"Total: {format_size(swap.total)}")
            print(f"Used: {format_size(swap.used)} ({colored_output(f'{swap.percent:.1f}%', 'yellow')})")
            print(f"Free: {format_size(swap.free)}")
            
            # Memory usage bar
            bar_width = 40
            used_width = int((memory.percent / 100) * bar_width)
            free_width = bar_width - used_width
            
            bar = colored_output("█" * used_width, "red") + colored_output("░" * free_width, "green")
            print(f"\nUsage: [{bar}] {memory.percent:.1f}%")
            
        except Exception as e:
            raise PyShellError(f"Failed to get memory information: {e}")
    
    def show_disk_info(self, args: List[str]):
        """Show disk usage information (disk command)."""
        self._require_psutil()
        
        try:
            print(colored_output("Disk Usage Information:", "green", bold=True))
            print(f"{'Device':<20} {'Total':<12} {'Used':<12} {'Free':<12} {'Use%':<6} {'Mount'}")
            print("-" * 80)
            
            # Get all disk partitions
            partitions = psutil.disk_partitions()
            
            for partition in partitions:
                try:
                    partition_usage = psutil.disk_usage(partition.mountpoint)
                    
                    total = format_size(partition_usage.total)
                    used = format_size(partition_usage.used)
                    free = format_size(partition_usage.free)
                    percent = (partition_usage.used / partition_usage.total) * 100
                    
                    # Color code usage percentage
                    if percent > 90:
                        percent_str = colored_output(f"{percent:.1f}%", "red")
                    elif percent > 80:
                        percent_str = colored_output(f"{percent:.1f}%", "yellow")
                    else:
                        percent_str = colored_output(f"{percent:.1f}%", "green")
                    
                    device = partition.device[:19] if len(partition.device) > 19 else partition.device
                    mountpoint = partition.mountpoint[:30] if len(partition.mountpoint) > 30 else partition.mountpoint
                    
                    print(f"{device:<20} {total:<12} {used:<12} {free:<12} {percent_str:<12} {mountpoint}")
                    
                except PermissionError:
                    # Some partitions may not be accessible
                    continue
                    
        except Exception as e:
            raise PyShellError(f"Failed to get disk information: {e}")
    
    def show_uptime(self, args: List[str]):
        """Show system uptime (uptime command)."""
        self._require_psutil()
        
        try:
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            current_time = datetime.now()
            uptime_delta = current_time - boot_time
            
            # Format uptime
            days = uptime_delta.days
            hours, remainder = divmod(uptime_delta.seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            
            uptime_str = f"{days} days, {hours} hours, {minutes} minutes"
            
            # Load averages (if available)
            try:
                load_avg = os.getloadavg()
                load_str = f"load average: {load_avg[0]:.2f}, {load_avg[1]:.2f}, {load_avg[2]:.2f}"
            except (AttributeError, OSError):
                load_str = "load average: not available"
            
            # User count
            try:
                users = len(psutil.users())
                user_str = f"{users} user{'s' if users != 1 else ''}"
            except:
                user_str = "unknown users"
            
            current_time_str = current_time.strftime("%H:%M:%S")
            
            print(f"{current_time_str} up {uptime_str}, {user_str}, {load_str}")
            print(f"System boot time: {boot_time.strftime('%Y-%m-%d %H:%M:%S')}")
            
        except Exception as e:
            raise PyShellError(f"Failed to get uptime information: {e}")
    
    def show_current_user(self, args: List[str]):
        """Show current user (whoami command)."""
        try:
            import getpass
            username = getpass.getuser()
            print(username)
            
            # Additional info if psutil is available
            if PSUTIL_AVAILABLE:
                try:
                    users = psutil.users()
                    for user in users:
                        if user.name == username:
                            print(f"Terminal: {user.terminal}")
                            print(f"Host: {user.host if user.host else 'localhost'}")
                            if user.started:
                                login_time = datetime.fromtimestamp(user.started)
                                print(f"Logged in: {login_time.strftime('%Y-%m-%d %H:%M:%S')}")
                            break
                except:
                    pass  # Ignore errors for additional info
                    
        except Exception as e:
            raise PyShellError(f"Failed to get user information: {e}")