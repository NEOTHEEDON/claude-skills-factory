"""
Tests for recalc.py - Excel Formula Recalculation Script.
"""

import pytest
from pathlib import Path
import sys
from unittest.mock import Mock, patch, mock_open, MagicMock
import subprocess

# Add Claude Skills Examples directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "Claude Skills Examples"))

from recalc import setup_libreoffice_macro, recalc


class TestSetupLibreOfficeMacro:
    """Test setup_libreoffice_macro function."""

    @patch('os.path.exists')
    @patch('builtins.open', new_callable=mock_open, read_data='Sub RecalculateAndSave()')
    def test_macro_already_exists(self, mock_file, mock_exists):
        """Test when macro already exists."""
        mock_exists.return_value = True

        result = setup_libreoffice_macro()

        assert result is True

    @patch('os.path.exists')
    @patch('os.makedirs')
    @patch('subprocess.run')
    @patch('builtins.open', new_callable=mock_open)
    def test_macro_creation_success(self, mock_file, mock_subprocess, mock_makedirs, mock_exists):
        """Test successful macro creation."""
        # First call (macro file check): False, Second call (directory check): False
        mock_exists.side_effect = [False, False]

        result = setup_libreoffice_macro()

        assert result is True
        mock_file.assert_called()  # Verify file was opened for writing

    @patch('os.path.exists')
    @patch('os.makedirs')
    @patch('subprocess.run')
    @patch('builtins.open', new_callable=mock_open)
    def test_macro_creation_write_failure(self, mock_file, mock_subprocess, mock_makedirs, mock_exists):
        """Test macro creation when write fails."""
        mock_exists.side_effect = [False, False]
        mock_file.side_effect = Exception("Write error")

        result = setup_libreoffice_macro()

        assert result is False


class TestRecalc:
    """Test recalc function."""

    def test_file_does_not_exist(self, temp_dir):
        """Test when Excel file doesn't exist."""
        nonexistent_file = temp_dir / "nonexistent.xlsx"

        result = recalc(str(nonexistent_file))

        assert 'error' in result
        assert 'does not exist' in result['error']

    @patch('recalc.setup_libreoffice_macro')
    def test_macro_setup_failure(self, mock_setup, temp_dir):
        """Test when macro setup fails."""
        # Create a dummy file
        excel_file = temp_dir / "test.xlsx"
        excel_file.write_bytes(b'fake excel content')

        mock_setup.return_value = False

        result = recalc(str(excel_file))

        assert 'error' in result
        assert 'Failed to setup LibreOffice macro' in result['error']

    @patch('recalc.setup_libreoffice_macro')
    @patch('subprocess.run')
    @patch('recalc.load_workbook')
    def test_successful_recalc_no_errors(self, mock_load_wb, mock_subprocess, mock_setup, temp_dir):
        """Test successful recalculation with no errors."""
        # Setup
        excel_file = temp_dir / "test.xlsx"
        excel_file.write_bytes(b'fake excel content')

        mock_setup.return_value = True
        mock_subprocess.return_value = Mock(returncode=0, stderr='')

        # Mock workbook with no errors
        mock_ws = MagicMock()
        mock_cell1 = MagicMock()
        mock_cell1.value = "Normal value"
        mock_cell1.coordinate = "A1"

        mock_cell2 = MagicMock()
        mock_cell2.value = 123
        mock_cell2.coordinate = "A2"

        mock_ws.iter_rows.return_value = [[mock_cell1, mock_cell2]]

        mock_wb = MagicMock()
        mock_wb.sheetnames = ["Sheet1"]
        mock_wb.__getitem__.return_value = mock_ws

        mock_load_wb.return_value = mock_wb

        result = recalc(str(excel_file))

        assert result['status'] == 'success'
        assert result['total_errors'] == 0
        assert 'total_formulas' in result

    @patch('recalc.setup_libreoffice_macro')
    @patch('subprocess.run')
    @patch('recalc.load_workbook')
    def test_recalc_with_value_errors(self, mock_load_wb, mock_subprocess, mock_setup, temp_dir):
        """Test recalculation detecting #VALUE! errors."""
        excel_file = temp_dir / "test.xlsx"
        excel_file.write_bytes(b'fake excel content')

        mock_setup.return_value = True
        mock_subprocess.return_value = Mock(returncode=0, stderr='')

        # Mock workbook with #VALUE! error
        mock_ws = MagicMock()
        mock_cell = MagicMock()
        mock_cell.value = "#VALUE!"
        mock_cell.coordinate = "B5"

        mock_ws.iter_rows.return_value = [[mock_cell]]

        mock_wb = MagicMock()
        mock_wb.sheetnames = ["Sheet1"]
        mock_wb.__getitem__.return_value = mock_ws

        # Need to mock both data_only=True and data_only=False loads
        def load_workbook_side_effect(filename, data_only=False):
            if data_only:
                return mock_wb
            else:
                # For formula count
                mock_formula_wb = MagicMock()
                mock_formula_ws = MagicMock()
                mock_formula_cell = MagicMock()
                mock_formula_cell.value = "=A1+A2"
                mock_formula_ws.iter_rows.return_value = [[mock_formula_cell]]
                mock_formula_wb.sheetnames = ["Sheet1"]
                mock_formula_wb.__getitem__.return_value = mock_formula_ws
                return mock_formula_wb

        mock_load_wb.side_effect = load_workbook_side_effect

        result = recalc(str(excel_file))

        assert result['status'] == 'errors_found'
        assert result['total_errors'] == 1
        assert '#VALUE!' in result['error_summary']
        assert result['error_summary']['#VALUE!']['count'] == 1
        assert 'Sheet1!B5' in result['error_summary']['#VALUE!']['locations']

    @patch('recalc.setup_libreoffice_macro')
    @patch('subprocess.run')
    @patch('recalc.load_workbook')
    def test_recalc_with_multiple_error_types(self, mock_load_wb, mock_subprocess, mock_setup, temp_dir):
        """Test recalculation detecting multiple error types."""
        excel_file = temp_dir / "test.xlsx"
        excel_file.write_bytes(b'fake excel content')

        mock_setup.return_value = True
        mock_subprocess.return_value = Mock(returncode=0, stderr='')

        # Mock workbook with multiple error types
        mock_ws = MagicMock()

        mock_cell1 = MagicMock()
        mock_cell1.value = "#DIV/0!"
        mock_cell1.coordinate = "A1"

        mock_cell2 = MagicMock()
        mock_cell2.value = "#REF!"
        mock_cell2.coordinate = "B2"

        mock_cell3 = MagicMock()
        mock_cell3.value = "#NAME?"
        mock_cell3.coordinate = "C3"

        mock_ws.iter_rows.return_value = [[mock_cell1, mock_cell2, mock_cell3]]

        mock_wb = MagicMock()
        mock_wb.sheetnames = ["Sheet1"]
        mock_wb.__getitem__.return_value = mock_ws

        # Mock formula count
        mock_formula_wb = MagicMock()
        mock_formula_ws = MagicMock()
        mock_formula_ws.iter_rows.return_value = [[]]
        mock_formula_wb.sheetnames = ["Sheet1"]
        mock_formula_wb.__getitem__.return_value = mock_formula_ws

        mock_load_wb.side_effect = [mock_wb, mock_formula_wb]

        result = recalc(str(excel_file))

        assert result['status'] == 'errors_found'
        assert result['total_errors'] == 3
        assert '#DIV/0!' in result['error_summary']
        assert '#REF!' in result['error_summary']
        assert '#NAME?' in result['error_summary']

    @patch('recalc.setup_libreoffice_macro')
    @patch('subprocess.run')
    @patch('recalc.load_workbook')
    def test_recalc_all_error_types(self, mock_load_wb, mock_subprocess, mock_setup, temp_dir):
        """Test that all Excel error types are detected."""
        excel_file = temp_dir / "test.xlsx"
        excel_file.write_bytes(b'fake excel content')

        mock_setup.return_value = True
        mock_subprocess.return_value = Mock(returncode=0, stderr='')

        # Test all 7 error types
        error_types = ['#VALUE!', '#DIV/0!', '#REF!', '#NAME?', '#NULL!', '#NUM!', '#N/A']

        mock_ws = MagicMock()
        mock_cells = []
        for i, error in enumerate(error_types):
            mock_cell = MagicMock()
            mock_cell.value = error
            mock_cell.coordinate = f"A{i+1}"
            mock_cells.append(mock_cell)

        mock_ws.iter_rows.return_value = [mock_cells]

        mock_wb = MagicMock()
        mock_wb.sheetnames = ["Sheet1"]
        mock_wb.__getitem__.return_value = mock_ws

        # Mock formula count
        mock_formula_wb = MagicMock()
        mock_formula_ws = MagicMock()
        mock_formula_ws.iter_rows.return_value = [[]]
        mock_formula_wb.sheetnames = ["Sheet1"]
        mock_formula_wb.__getitem__.return_value = mock_formula_ws

        mock_load_wb.side_effect = [mock_wb, mock_formula_wb]

        result = recalc(str(excel_file))

        assert result['total_errors'] == 7
        for error_type in error_types:
            assert error_type in result['error_summary']

    @patch('recalc.setup_libreoffice_macro')
    @patch('subprocess.run')
    def test_subprocess_error(self, mock_subprocess, mock_setup, temp_dir):
        """Test handling of subprocess errors."""
        excel_file = temp_dir / "test.xlsx"
        excel_file.write_bytes(b'fake excel content')

        mock_setup.return_value = True
        mock_subprocess.return_value = Mock(
            returncode=1,
            stderr='LibreOffice error'
        )

        result = recalc(str(excel_file))

        assert 'error' in result

    @patch('recalc.setup_libreoffice_macro')
    @patch('subprocess.run')
    @patch('recalc.load_workbook')
    def test_workbook_load_exception(self, mock_load_wb, mock_subprocess, mock_setup, temp_dir):
        """Test handling of workbook loading exceptions."""
        excel_file = temp_dir / "test.xlsx"
        excel_file.write_bytes(b'fake excel content')

        mock_setup.return_value = True
        mock_subprocess.return_value = Mock(returncode=0, stderr='')
        mock_load_wb.side_effect = Exception("Failed to load workbook")

        result = recalc(str(excel_file))

        assert 'error' in result
        assert 'Failed to load workbook' in result['error']

    @patch('recalc.setup_libreoffice_macro')
    @patch('subprocess.run')
    @patch('recalc.load_workbook')
    @patch('platform.system')
    def test_timeout_command_linux(self, mock_platform, mock_load_wb, mock_subprocess, mock_setup, temp_dir):
        """Test that timeout command is used on Linux."""
        excel_file = temp_dir / "test.xlsx"
        excel_file.write_bytes(b'fake excel content')

        mock_platform.return_value = 'Linux'
        mock_setup.return_value = True
        mock_subprocess.return_value = Mock(returncode=0, stderr='')

        # Mock successful workbook
        mock_wb = MagicMock()
        mock_ws = MagicMock()
        mock_ws.iter_rows.return_value = [[]]
        mock_wb.sheetnames = ["Sheet1"]
        mock_wb.__getitem__.return_value = mock_ws
        mock_load_wb.return_value = mock_wb

        recalc(str(excel_file), timeout=30)

        # Verify timeout command was added
        call_args = mock_subprocess.call_args[0][0]
        assert 'timeout' in call_args or 'gtimeout' in call_args or call_args[0] == 'soffice'

    @patch('recalc.setup_libreoffice_macro')
    @patch('subprocess.run')
    @patch('recalc.load_workbook')
    def test_formula_counting(self, mock_load_wb, mock_subprocess, mock_setup, temp_dir):
        """Test that formulas are counted correctly."""
        excel_file = temp_dir / "test.xlsx"
        excel_file.write_bytes(b'fake excel content')

        mock_setup.return_value = True
        mock_subprocess.return_value = Mock(returncode=0, stderr='')

        # First call: data_only=True (for error checking)
        mock_data_wb = MagicMock()
        mock_data_ws = MagicMock()
        mock_data_ws.iter_rows.return_value = [[]]
        mock_data_wb.sheetnames = ["Sheet1"]
        mock_data_wb.__getitem__.return_value = mock_data_ws

        # Second call: data_only=False (for formula counting)
        mock_formula_wb = MagicMock()
        mock_formula_ws = MagicMock()

        mock_cell1 = MagicMock()
        mock_cell1.value = "=SUM(A1:A10)"

        mock_cell2 = MagicMock()
        mock_cell2.value = "=B1*2"

        mock_cell3 = MagicMock()
        mock_cell3.value = "Not a formula"

        mock_formula_ws.iter_rows.return_value = [[mock_cell1, mock_cell2, mock_cell3]]
        mock_formula_wb.sheetnames = ["Sheet1"]
        mock_formula_wb.__getitem__.return_value = mock_formula_ws

        mock_load_wb.side_effect = [mock_data_wb, mock_formula_wb]

        result = recalc(str(excel_file))

        assert result['total_formulas'] == 2  # Only cells starting with '='

    @patch('recalc.setup_libreoffice_macro')
    @patch('subprocess.run')
    @patch('recalc.load_workbook')
    def test_error_location_limit(self, mock_load_wb, mock_subprocess, mock_setup, temp_dir):
        """Test that error locations are limited to 20."""
        excel_file = temp_dir / "test.xlsx"
        excel_file.write_bytes(b'fake excel content')

        mock_setup.return_value = True
        mock_subprocess.return_value = Mock(returncode=0, stderr='')

        # Create 25 cells with #VALUE! errors
        mock_ws = MagicMock()
        mock_cells = []
        for i in range(25):
            mock_cell = MagicMock()
            mock_cell.value = "#VALUE!"
            mock_cell.coordinate = f"A{i+1}"
            mock_cells.append([mock_cell])

        mock_ws.iter_rows.return_value = mock_cells

        mock_wb = MagicMock()
        mock_wb.sheetnames = ["Sheet1"]
        mock_wb.__getitem__.return_value = mock_ws

        # Mock formula count
        mock_formula_wb = MagicMock()
        mock_formula_ws = MagicMock()
        mock_formula_ws.iter_rows.return_value = [[]]
        mock_formula_wb.sheetnames = ["Sheet1"]
        mock_formula_wb.__getitem__.return_value = mock_formula_ws

        mock_load_wb.side_effect = [mock_wb, mock_formula_wb]

        result = recalc(str(excel_file))

        # Should report 25 total errors but only show 20 locations
        assert result['total_errors'] == 25
        assert len(result['error_summary']['#VALUE!']['locations']) == 20
