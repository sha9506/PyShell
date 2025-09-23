"""
Unit tests for PyShell command functionality.

Tests file and directory operations including listing, creating, copying,
moving, and deleting files and directories.
"""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from pyshell.commands import CommandHandler
from pyshell.utils import PyShellError


class TestCommandHandler(unittest.TestCase):
    """Test cases for CommandHandler class."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.handler = CommandHandler()
        self.test_dir = tempfile.mkdtemp()
        self.original_cwd = os.getcwd()
        os.chdir(self.test_dir)
    
    def tearDown(self):
        """Clean up test fixtures."""
        os.chdir(self.original_cwd)
        # Clean up test directory
        import shutil
        shutil.rmtree(self.test_dir, ignore_errors=True)
    
    def test_list_directory_empty(self):
        """Test listing an empty directory."""
        with patch('builtins.print') as mock_print:
            self.handler.list_directory([])
            # Should not print anything for empty directory
            mock_print.assert_not_called()
    
    def test_list_directory_with_files(self):
        """Test listing directory with files."""
        # Create test files
        Path('test_file.txt').touch()
        Path('test_dir').mkdir()
        
        with patch('builtins.print') as mock_print:
            self.handler.list_directory([])
            mock_print.assert_called()
    
    def test_list_directory_long_format(self):
        """Test listing directory in long format."""
        Path('test_file.txt').touch()
        
        with patch('builtins.print') as mock_print:
            self.handler.list_directory(['-l'])
            mock_print.assert_called()
    
    def test_list_directory_nonexistent(self):
        """Test listing nonexistent directory."""
        with self.assertRaises(PyShellError):
            self.handler.list_directory(['nonexistent'])
    
    def test_make_directory_success(self):
        """Test creating directory successfully."""
        with patch('builtins.print') as mock_print:
            self.handler.make_directory(['test_new_dir'])
            self.assertTrue(Path('test_new_dir').exists())
            self.assertTrue(Path('test_new_dir').is_dir())
            mock_print.assert_called_with(unittest.mock.ANY)  # Check that success message was printed
    
    def test_make_directory_already_exists(self):
        """Test creating directory that already exists."""
        Path('existing_dir').mkdir()
        
        with self.assertRaises(PyShellError):
            self.handler.make_directory(['existing_dir'])
    
    def test_make_directory_with_parents(self):
        """Test creating directory with parent directories."""
        with patch('builtins.print'):
            self.handler.make_directory(['-p', 'parent/child/grandchild'])
            self.assertTrue(Path('parent/child/grandchild').exists())
            self.assertTrue(Path('parent/child/grandchild').is_dir())
    
    def test_make_directory_no_args(self):
        """Test make_directory with no arguments."""
        with self.assertRaises(PyShellError):
            self.handler.make_directory([])
    
    def test_remove_directory_success(self):
        """Test removing empty directory successfully."""
        Path('test_dir').mkdir()
        
        with patch('builtins.print') as mock_print:
            self.handler.remove_directory(['test_dir'])
            self.assertFalse(Path('test_dir').exists())
            mock_print.assert_called_with(unittest.mock.ANY)
    
    def test_remove_directory_not_empty(self):
        """Test removing non-empty directory."""
        test_dir = Path('test_dir')
        test_dir.mkdir()
        (test_dir / 'file.txt').touch()
        
        with self.assertRaises(PyShellError):
            self.handler.remove_directory(['test_dir'])
    
    def test_remove_directory_nonexistent(self):
        """Test removing nonexistent directory."""
        with self.assertRaises(PyShellError):
            self.handler.remove_directory(['nonexistent'])
    
    def test_remove_file_success(self):
        """Test removing file successfully."""
        Path('test_file.txt').touch()
        
        with patch('builtins.print') as mock_print:
            self.handler.remove_file(['test_file.txt'])
            self.assertFalse(Path('test_file.txt').exists())
            mock_print.assert_called_with(unittest.mock.ANY)
    
    def test_remove_file_nonexistent(self):
        """Test removing nonexistent file."""
        with self.assertRaises(PyShellError):
            self.handler.remove_file(['nonexistent.txt'])
    
    def test_remove_file_force(self):
        """Test removing nonexistent file with force flag."""
        with patch('builtins.print'):
            # Should not raise error with force flag
            self.handler.remove_file(['-f', 'nonexistent.txt'])
    
    def test_remove_file_directory_without_recursive(self):
        """Test removing directory without recursive flag."""
        Path('test_dir').mkdir()
        
        with self.assertRaises(PyShellError):
            self.handler.remove_file(['test_dir'])
    
    def test_copy_file_success(self):
        """Test copying file successfully."""
        source_file = Path('source.txt')
        source_file.write_text('test content')
        
        with patch('builtins.print') as mock_print:
            self.handler.copy_file(['source.txt', 'destination.txt'])
            self.assertTrue(Path('destination.txt').exists())
            self.assertEqual(Path('destination.txt').read_text(), 'test content')
            mock_print.assert_called_with(unittest.mock.ANY)
    
    def test_copy_file_to_directory(self):
        """Test copying file to directory."""
        source_file = Path('source.txt')
        source_file.write_text('test content')
        Path('target_dir').mkdir()
        
        with patch('builtins.print'):
            self.handler.copy_file(['source.txt', 'target_dir'])
            self.assertTrue(Path('target_dir/source.txt').exists())
    
    def test_copy_file_nonexistent_source(self):
        """Test copying nonexistent file."""
        with self.assertRaises(PyShellError):
            self.handler.copy_file(['nonexistent.txt', 'destination.txt'])
    
    def test_move_file_success(self):
        """Test moving file successfully."""
        source_file = Path('source.txt')
        source_file.write_text('test content')
        
        with patch('builtins.print') as mock_print:
            self.handler.move_file(['source.txt', 'destination.txt'])
            self.assertFalse(Path('source.txt').exists())
            self.assertTrue(Path('destination.txt').exists())
            self.assertEqual(Path('destination.txt').read_text(), 'test content')
            mock_print.assert_called_with(unittest.mock.ANY)
    
    def test_create_file_success(self):
        """Test creating file successfully."""
        with patch('builtins.print') as mock_print:
            self.handler.create_file(['new_file.txt'])
            self.assertTrue(Path('new_file.txt').exists())
            mock_print.assert_called_with(unittest.mock.ANY)
    
    def test_show_file_content_success(self):
        """Test showing file content successfully."""
        test_file = Path('test.txt')
        test_file.write_text('Hello, World!')
        
        with patch('builtins.print') as mock_print:
            self.handler.show_file_content(['test.txt'])
            mock_print.assert_called_with('Hello, World!', end='')
    
    def test_show_file_content_nonexistent(self):
        """Test showing content of nonexistent file."""
        with self.assertRaises(PyShellError):
            self.handler.show_file_content(['nonexistent.txt'])
    
    def test_show_file_content_directory(self):
        """Test showing content of directory (should fail)."""
        Path('test_dir').mkdir()
        
        with self.assertRaises(PyShellError):
            self.handler.show_file_content(['test_dir'])
    
    def test_show_file_head_default(self):
        """Test showing head of file with default lines."""
        test_file = Path('test.txt')
        content = '\n'.join([f'Line {i}' for i in range(1, 21)])  # 20 lines
        test_file.write_text(content)
        
        with patch('builtins.print') as mock_print:
            self.handler.show_file_head(['test.txt'])
            # Should print first 10 lines
            self.assertEqual(mock_print.call_count, 10)
    
    def test_show_file_head_custom_lines(self):
        """Test showing head of file with custom number of lines."""
        test_file = Path('test.txt')
        content = '\n'.join([f'Line {i}' for i in range(1, 21)])  # 20 lines
        test_file.write_text(content)
        
        with patch('builtins.print') as mock_print:
            self.handler.show_file_head(['-n', '5', 'test.txt'])
            # Should print first 5 lines
            self.assertEqual(mock_print.call_count, 5)
    
    def test_show_file_tail_default(self):
        """Test showing tail of file with default lines."""
        test_file = Path('test.txt')
        content = '\n'.join([f'Line {i}' for i in range(1, 21)])  # 20 lines
        test_file.write_text(content)
        
        with patch('builtins.print') as mock_print:
            self.handler.show_file_tail(['test.txt'])
            # Should print last 10 lines
            self.assertEqual(mock_print.call_count, 10)


class TestCommandEdgeCases(unittest.TestCase):
    """Test edge cases and error conditions."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.handler = CommandHandler()
    
    def test_command_with_special_characters(self):
        """Test commands with special characters in filenames."""
        # This would need more sophisticated testing in a real environment
        pass
    
    def test_command_with_unicode_filenames(self):
        """Test commands with unicode filenames."""
        # This would need more sophisticated testing in a real environment
        pass
    
    def test_permission_errors(self):
        """Test handling of permission errors."""
        # This would need to simulate permission errors
        pass


if __name__ == '__main__':
    unittest.main()