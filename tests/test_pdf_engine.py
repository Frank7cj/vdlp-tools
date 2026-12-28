"""
test_pdf_engine.py - Tests for the PDFEngine logic.
"""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from src.logic.pdf_engine import PDFEngine

class TestPDFEngine(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.engine = PDFEngine()
        self.engine.output_directory = os.path.join(self.temp_dir.name, "output")
        os.makedirs(self.engine.output_directory)

    def test_convert_images_to_pdf(self):
        image_path = Path(self.temp_dir.name) / "page.png"
        Image.new("RGB", (40, 30), "red").save(image_path)

        self.assertTrue(
            self.engine.convert_images_to_pdf([(str(image_path), 90)], "converted.pdf")
        )
        pdf_path = Path(self.engine.output_directory) / "converted.pdf"
        self.assertTrue(pdf_path.is_file())
        self.assertTrue(pdf_path.read_bytes().startswith(b"%PDF-"))
        image_path.unlink()

    def test_estimation_and_compression_use_selected_level(self):
        input_path = Path(self.temp_dir.name) / "input.pdf"
        input_path.write_bytes(b"%PDF-test")
        expected_settings = {
            "high": "/screen",
            "normal": "/ebook",
            "low": "/printer",
        }

        def fake_ghostscript(command, **kwargs):
            output_path = next(
                arg.split("=", 1)[1] for arg in command if arg.startswith("-sOutputFile=")
            )
            Path(output_path).write_bytes(b"%PDF-result")

        with patch.object(self.engine, "_find_gs_executable", return_value="gs"), patch(
            "src.logic.pdf_engine.subprocess.run", side_effect=fake_ghostscript
        ) as run:
            for level, setting in expected_settings.items():
                with self.subTest(level=level):
                    estimate = self.engine.get_compressed_size(str(input_path), level)
                    self.assertEqual(estimate, len(b"%PDF-result"))
                    self.assertTrue(self.engine.compress_pdf(str(input_path), level))
                    commands = [call.args[0] for call in run.call_args_list[-2:]]
                    self.assertTrue(all(f"-dPDFSETTINGS={setting}" in cmd for cmd in commands))

if __name__ == "__main__":
    unittest.main()
