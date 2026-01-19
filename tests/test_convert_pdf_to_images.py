"""
Tests for convert_pdf_to_images.py - PDF to PNG conversion script.
"""

import pytest
from pathlib import Path
import sys
from unittest.mock import Mock, patch, MagicMock
from PIL import Image

# Add Claude Skills Examples directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "Claude Skills Examples"))

from convert_pdf_to_images import convert


class TestConvertPdfToImages:
    """Test convert function."""

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_basic(self, mock_convert, temp_dir):
        """Test basic PDF conversion."""
        # Mock PDF images
        mock_image1 = MagicMock(spec=Image.Image)
        mock_image1.size = (800, 600)
        mock_image1.save = Mock()

        mock_image2 = MagicMock(spec=Image.Image)
        mock_image2.size = (800, 600)
        mock_image2.save = Mock()

        mock_convert.return_value = [mock_image1, mock_image2]

        # Convert
        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        convert(str(pdf_path), str(output_dir))

        # Verify conversion was called
        mock_convert.assert_called_once_with(str(pdf_path), dpi=200)

        # Verify images were saved
        assert mock_image1.save.called
        assert mock_image2.save.called

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_scales_large_images(self, mock_convert, temp_dir):
        """Test that large images are scaled down."""
        # Mock large image (2000x1500)
        mock_image = MagicMock(spec=Image.Image)
        mock_image.size = (2000, 1500)

        # Mock resize method to return a new mock with new size
        mock_resized = MagicMock(spec=Image.Image)
        mock_resized.size = (1000, 750)  # Scaled down
        mock_resized.save = Mock()
        mock_image.resize.return_value = mock_resized

        mock_convert.return_value = [mock_image]

        # Convert with max_dim=1000
        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        convert(str(pdf_path), str(output_dir), max_dim=1000)

        # Verify resize was called
        mock_image.resize.assert_called_once()

        # Check that resize was called with correct dimensions
        resize_args = mock_image.resize.call_args[0][0]
        width, height = resize_args
        assert width <= 1000
        assert height <= 1000

        # Verify resized image was saved
        mock_resized.save.assert_called_once()

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_preserves_aspect_ratio(self, mock_convert, temp_dir):
        """Test that scaling preserves aspect ratio."""
        # Mock image with 4:3 aspect ratio (1600x1200)
        mock_image = MagicMock(spec=Image.Image)
        mock_image.size = (1600, 1200)

        mock_resized = MagicMock(spec=Image.Image)
        mock_resized.save = Mock()
        mock_image.resize.return_value = mock_resized

        mock_convert.return_value = [mock_image]

        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        convert(str(pdf_path), str(output_dir), max_dim=1000)

        # Verify resize was called with correct proportional dimensions
        resize_args = mock_image.resize.call_args[0][0]
        width, height = resize_args

        # Should maintain 4:3 aspect ratio
        # With max_dim=1000, should be scaled to 1000x750
        assert width == 1000
        assert height == 750

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_wide_image(self, mock_convert, temp_dir):
        """Test scaling of very wide images."""
        # Mock very wide image (3000x500)
        mock_image = MagicMock(spec=Image.Image)
        mock_image.size = (3000, 500)

        mock_resized = MagicMock(spec=Image.Image)
        mock_resized.save = Mock()
        mock_image.resize.return_value = mock_resized

        mock_convert.return_value = [mock_image]

        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        convert(str(pdf_path), str(output_dir), max_dim=1000)

        # Should be scaled based on width (limiting dimension)
        resize_args = mock_image.resize.call_args[0][0]
        width, height = resize_args

        assert width == 1000
        # Height should be scaled proportionally: 1000 * (500/3000) = 166.67
        assert 166 <= height <= 167

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_tall_image(self, mock_convert, temp_dir):
        """Test scaling of very tall images."""
        # Mock very tall image (500x3000)
        mock_image = MagicMock(spec=Image.Image)
        mock_image.size = (500, 3000)

        mock_resized = MagicMock(spec=Image.Image)
        mock_resized.save = Mock()
        mock_image.resize.return_value = mock_resized

        mock_convert.return_value = [mock_image]

        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        convert(str(pdf_path), str(output_dir), max_dim=1000)

        # Should be scaled based on height (limiting dimension)
        resize_args = mock_image.resize.call_args[0][0]
        width, height = resize_args

        assert height == 1000
        # Width should be scaled proportionally: 1000 * (500/3000) = 166.67
        assert 166 <= width <= 167

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_no_scaling_needed(self, mock_convert, temp_dir):
        """Test that small images are not scaled up."""
        # Mock small image (500x400)
        mock_image = MagicMock(spec=Image.Image)
        mock_image.size = (500, 400)
        mock_image.save = Mock()

        mock_convert.return_value = [mock_image]

        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        convert(str(pdf_path), str(output_dir), max_dim=1000)

        # Should NOT call resize for images under max_dim
        mock_image.resize.assert_not_called()

        # Should save original image
        mock_image.save.assert_called_once()

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_multiple_pages(self, mock_convert, temp_dir):
        """Test conversion of multi-page PDF."""
        # Mock 5 pages
        mock_images = []
        for i in range(5):
            mock_img = MagicMock(spec=Image.Image)
            mock_img.size = (800, 600)
            mock_img.save = Mock()
            mock_images.append(mock_img)

        mock_convert.return_value = mock_images

        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        convert(str(pdf_path), str(output_dir))

        # Verify all 5 pages were saved
        for mock_img in mock_images:
            mock_img.save.assert_called_once()

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_output_filenames(self, mock_convert, temp_dir):
        """Test that output filenames are correct."""
        # Mock 3 pages
        mock_images = []
        for i in range(3):
            mock_img = MagicMock(spec=Image.Image)
            mock_img.size = (800, 600)
            mock_img.save = Mock()
            mock_images.append(mock_img)

        mock_convert.return_value = mock_images

        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        convert(str(pdf_path), str(output_dir))

        # Verify filenames are page_1.png, page_2.png, page_3.png
        expected_files = [
            str(output_dir / "page_1.png"),
            str(output_dir / "page_2.png"),
            str(output_dir / "page_3.png")
        ]

        for i, mock_img in enumerate(mock_images):
            actual_path = mock_img.save.call_args[0][0]
            assert actual_path == expected_files[i]

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_custom_max_dim(self, mock_convert, temp_dir):
        """Test conversion with custom max_dim parameter."""
        # Mock large image
        mock_image = MagicMock(spec=Image.Image)
        mock_image.size = (2000, 2000)

        mock_resized = MagicMock(spec=Image.Image)
        mock_resized.save = Mock()
        mock_image.resize.return_value = mock_resized

        mock_convert.return_value = [mock_image]

        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        # Use custom max_dim of 500
        convert(str(pdf_path), str(output_dir), max_dim=500)

        # Verify scaled to 500x500
        resize_args = mock_image.resize.call_args[0][0]
        width, height = resize_args
        assert width == 500
        assert height == 500

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_default_dpi(self, mock_convert, temp_dir):
        """Test that default DPI is 200."""
        mock_image = MagicMock(spec=Image.Image)
        mock_image.size = (800, 600)
        mock_image.save = Mock()

        mock_convert.return_value = [mock_image]

        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        convert(str(pdf_path), str(output_dir))

        # Verify DPI parameter
        mock_convert.assert_called_once_with(str(pdf_path), dpi=200)

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_empty_pdf(self, mock_convert, temp_dir):
        """Test handling of empty PDF (no pages)."""
        # Mock empty PDF
        mock_convert.return_value = []

        pdf_path = temp_dir / "empty.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        # Should complete without errors
        convert(str(pdf_path), str(output_dir))

        # No images should be saved
        assert len(list(output_dir.glob("*.png"))) == 0

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_exact_max_dim(self, mock_convert, temp_dir):
        """Test image that is exactly max_dim size."""
        # Mock image exactly 1000x1000
        mock_image = MagicMock(spec=Image.Image)
        mock_image.size = (1000, 1000)
        mock_image.save = Mock()

        mock_convert.return_value = [mock_image]

        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        convert(str(pdf_path), str(output_dir), max_dim=1000)

        # Should NOT resize (neither dimension exceeds max_dim)
        mock_image.resize.assert_not_called()
        mock_image.save.assert_called_once()

    @patch('convert_pdf_to_images.convert_from_path')
    def test_convert_one_dimension_exact(self, mock_convert, temp_dir):
        """Test image where one dimension equals max_dim and other is smaller."""
        # Mock image 1000x500
        mock_image = MagicMock(spec=Image.Image)
        mock_image.size = (1000, 500)
        mock_image.save = Mock()

        mock_convert.return_value = [mock_image]

        pdf_path = temp_dir / "test.pdf"
        output_dir = temp_dir / "output"
        output_dir.mkdir()

        convert(str(pdf_path), str(output_dir), max_dim=1000)

        # Should NOT resize (no dimension exceeds max_dim)
        mock_image.resize.assert_not_called()
        mock_image.save.assert_called_once()
