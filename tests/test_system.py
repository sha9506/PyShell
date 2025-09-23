"""
Unit tests for PyShell system monitoring functionality.

Tests system information commands including process listing, CPU monitoring,
memory usage, disk usage, and other system utilities.
"""

import os
import sys
import unittest
from unittest.mock import patch, MagicMock, Mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from pyshell.system import SystemMonitor
from pyshell.utils import PyShellError


class TestSystemMonitor(unittest.TestCase):
    """Test cases for SystemMonitor class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.monitor = SystemMonitor()
    
    @patch('pyshell.system.PSUTIL_AVAILABLE', False)
    def test_psutil_not_available(self):
        """Test behavior when psutil is not available."""
        monitor = SystemMonitor()
        
        with self.assertRaises(PyShellError):
            monitor.list_processes([])
    
    @patch('pyshell.system.PSUTIL_AVAILABLE', True)
    @patch('pyshell.system.psutil')
    def test_list_processes_basic(self, mock_psutil):
        """Test basic process listing."""
        # Mock process data
        mock_proc1 = MagicMock()
        mock_proc1.info = {
            'pid': 1234,
            'name': 'test_process',
            'username': 'testuser',
            'cpu_percent': 5.0,
            'memory_percent': 10.0,
            'status': 'running'
        }
        
        mock_proc2 = MagicMock()
        mock_proc2.info = {
            'pid': 5678,
            'name': 'another_process',
            'username': 'testuser',
            'cpu_percent': 2.5,
            'memory_percent': 5.0,
            'status': 'sleeping'
        }
        
        mock_psutil.process_iter.return_value = [mock_proc1, mock_proc2]
        
        with patch('os.getlogin', return_value='testuser'):
            with patch('builtins.print') as mock_print:
                self.monitor.list_processes([])
                mock_print.assert_called()
    
    @patch('pyshell.system.PSUTIL_AVAILABLE', True)
    @patch('pyshell.system.psutil')
    def test_list_processes_detailed(self, mock_psutil):
        """Test detailed process listing."""
        mock_proc = MagicMock()
        mock_proc.info = {
            'pid': 1234,
            'name': 'test_process',
            'username': 'testuser',
            'cpu_percent': 5.0,
            'memory_percent': 10.0,
            'status': 'running'
        }
        
        mock_psutil.process_iter.return_value = [mock_proc]
        
        with patch('os.getlogin', return_value='testuser'):
            with patch('builtins.print') as mock_print:
                self.monitor.list_processes(['-l'])
                mock_print.assert_called()
    
    @patch('pyshell.system.PSUTIL_AVAILABLE', True)
    @patch('pyshell.system.psutil')
    @patch('time.sleep')  # Mock sleep to speed up test
    def test_show_top_processes(self, mock_sleep, mock_psutil):
        """Test showing top processes by CPU usage."""
        mock_proc1 = MagicMock()
        mock_proc1.info = {
            'pid': 1234,
            'name': 'high_cpu_process',
            'username': 'testuser',
            'cpu_percent': 0,  # Initial value
            'memory_percent': 10.0
        }
        mock_proc1.cpu_percent.return_value = 75.0  # High CPU usage
        
        mock_proc2 = MagicMock()
        mock_proc2.info = {
            'pid': 5678,
            'name': 'low_cpu_process',
            'username': 'testuser',
            'cpu_percent': 0,  # Initial value
            'memory_percent': 5.0
        }
        mock_proc2.cpu_percent.return_value = 2.0  # Low CPU usage
        
        mock_psutil.process_iter.return_value = [mock_proc1, mock_proc2]
        
        with patch('builtins.print') as mock_print:
            self.monitor.show_top_processes(['5'])
            mock_print.assert_called()
    
    @patch('pyshell.system.PSUTIL_AVAILABLE', True)
    @patch('pyshell.system.psutil')
    def test_show_cpu_info(self, mock_psutil):
        """Test showing CPU information."""
        mock_psutil.cpu_percent.return_value = [25.0, 30.0, 15.0, 20.0]  # Per-core usage
        mock_psutil.cpu_count.side_effect = lambda logical=True: 4 if logical else 2
        
        # Mock CPU frequency
        mock_freq = MagicMock()
        mock_freq.current = 2400.0
        mock_freq.max = 3000.0
        mock_psutil.cpu_freq.return_value = mock_freq
        
        with patch('builtins.print') as mock_print:
            self.monitor.show_cpu_info([])
            mock_print.assert_called()
    
    @patch('pyshell.system.PSUTIL_AVAILABLE', True)
    @patch('pyshell.system.psutil')
    def test_show_memory_info(self, mock_psutil):
        """Test showing memory information."""
        # Mock virtual memory
        mock_vmem = MagicMock()
        mock_vmem.total = 8589934592  # 8GB
        mock_vmem.available = 4294967296  # 4GB
        mock_vmem.used = 4294967296  # 4GB
        mock_vmem.free = 4294967296  # 4GB
        mock_vmem.percent = 50.0
        mock_psutil.virtual_memory.return_value = mock_vmem
        
        # Mock swap memory
        mock_swap = MagicMock()
        mock_swap.total = 4294967296  # 4GB
        mock_swap.used = 1073741824  # 1GB
        mock_swap.free = 3221225472  # 3GB
        mock_swap.percent = 25.0
        mock_psutil.swap_memory.return_value = mock_swap
        
        with patch('builtins.print') as mock_print:
            self.monitor.show_memory_info([])
            mock_print.assert_called()
    
    @patch('pyshell.system.PSUTIL_AVAILABLE', True)
    @patch('pyshell.system.psutil')
    def test_show_disk_info(self, mock_psutil):
        """Test showing disk information."""
        # Mock disk partitions
        mock_partition1 = MagicMock()
        mock_partition1.device = '/dev/sda1'
        mock_partition1.mountpoint = '/'
        
        mock_partition2 = MagicMock()
        mock_partition2.device = '/dev/sda2'
        mock_partition2.mountpoint = '/home'
        
        mock_psutil.disk_partitions.return_value = [mock_partition1, mock_partition2]
        
        # Mock disk usage
        mock_usage1 = MagicMock()
        mock_usage1.total = 107374182400  # 100GB
        mock_usage1.used = 53687091200  # 50GB
        mock_usage1.free = 53687091200  # 50GB
        
        mock_usage2 = MagicMock()
        mock_usage2.total = 214748364800  # 200GB
        mock_usage2.used = 64424509440  # 60GB
        mock_usage2.free = 150323855360  # 140GB
        
        mock_psutil.disk_usage.side_effect = [mock_usage1, mock_usage2]
        
        with patch('builtins.print') as mock_print:
            self.monitor.show_disk_info([])
            mock_print.assert_called()
    
    @patch('pyshell.system.PSUTIL_AVAILABLE', True)
    @patch('pyshell.system.psutil')
    def test_show_uptime(self, mock_psutil):
        """Test showing system uptime."""
        # Mock boot time (2 days ago)
        boot_timestamp = 1609459200.0  # Example timestamp
        mock_psutil.boot_time.return_value = boot_timestamp
        
        # Mock users
        mock_user1 = MagicMock()
        mock_user1.name = 'user1'
        mock_user2 = MagicMock()
        mock_user2.name = 'user2'
        mock_psutil.users.return_value = [mock_user1, mock_user2]
        
        with patch('builtins.print') as mock_print:
            with patch('os.getloadavg', return_value=(0.5, 0.3, 0.2)):
                self.monitor.show_uptime([])
                mock_print.assert_called()
    
    @patch('pyshell.system.PSUTIL_AVAILABLE', True)
    @patch('pyshell.system.psutil')
    def test_show_current_user(self, mock_psutil):
        """Test showing current user information."""
        # Mock user information
        mock_user = MagicMock()
        mock_user.name = 'testuser'
        mock_user.terminal = 'pts/0'
        mock_user.host = 'localhost'
        mock_user.started = 1609459200.0
        
        mock_psutil.users.return_value = [mock_user]
        
        with patch('getpass.getuser', return_value='testuser'):
            with patch('builtins.print') as mock_print:
                self.monitor.show_current_user([])
                mock_print.assert_called()
    
    @patch('pyshell.system.PSUTIL_AVAILABLE', True)
    @patch('pyshell.system.psutil')
    def test_process_access_denied(self, mock_psutil):
        """Test handling of AccessDenied exceptions."""
        mock_proc = MagicMock()
        mock_proc.info = {
            'pid': 1234,
            'name': 'restricted_process',
            'username': 'root',
            'cpu_percent': 0,
            'memory_percent': 0,
            'status': 'running'
        }
        
        # Simulate AccessDenied for the second iteration
        def side_effect(*args, **kwargs):
            from pyshell.system import psutil
            raise psutil.AccessDenied()
        
        mock_psutil.process_iter.return_value = [mock_proc]
        mock_proc.info = side_effect
        
        with patch('os.getlogin', return_value='testuser'):
            with patch('builtins.print'):
                # Should not raise exception, just skip inaccessible processes
                self.monitor.list_processes([])
    
    def test_error_handling(self):
        """Test error handling in various scenarios."""
        with patch('pyshell.system.PSUTIL_AVAILABLE', True):
            with patch('pyshell.system.psutil') as mock_psutil:
                mock_psutil.process_iter.side_effect = Exception("Test error")
                
                with self.assertRaises(PyShellError):
                    self.monitor.list_processes([])


class TestSystemMonitorUtilities(unittest.TestCase):
    """Test utility functions in system monitoring."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.monitor = SystemMonitor()
    
    def test_initialization_without_psutil(self):
        """Test initialization when psutil is not available."""
        with patch('pyshell.system.PSUTIL_AVAILABLE', False):
            with patch('builtins.print') as mock_print:
                monitor = SystemMonitor()
                mock_print.assert_called_with(unittest.mock.ANY)
    
    def test_require_psutil_check(self):
        """Test the _require_psutil method."""
        with patch('pyshell.system.PSUTIL_AVAILABLE', False):
            monitor = SystemMonitor()
            with self.assertRaises(PyShellError):
                monitor._require_psutil()


if __name__ == '__main__':
    unittest.main()