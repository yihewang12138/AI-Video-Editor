from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from ai_video_editor.ffmpeg_service import (
    VideoProcessingError,
    trim_video,
    validate_input,
)


class ValidateInputTests(unittest.TestCase):
    def test_rejects_non_mp4(self):
        with self.assertRaisesRegex(ValueError, "MP4"):
            validate_input(Path("clip.mov"), 40)

    def test_rejects_non_positive_duration(self):
        with tempfile.TemporaryDirectory() as folder:
            video = Path(folder, "clip.mp4")
            video.touch()
            with self.assertRaisesRegex(ValueError, "greater than zero"):
                validate_input(video, 0)


class TrimVideoTests(unittest.TestCase):
    @patch("ai_video_editor.ffmpeg_service.shutil.which", return_value="ffmpeg")
    @patch("ai_video_editor.ffmpeg_service.subprocess.run")
    def test_creates_output_beside_input(self, run_mock, _which_mock):
        run_mock.return_value = subprocess.CompletedProcess([], 0, "", "")
        with tempfile.TemporaryDirectory() as folder:
            video = Path(folder, "clip.mp4")
            video.touch()
            output = trim_video(video, 12.5)

            self.assertEqual(output, Path(folder, "output.mp4"))
            self.assertTrue(output.exists())
            command = run_mock.call_args.args[0]
            self.assertEqual(command[command.index("-t") + 1], "12.5")

    @patch("ai_video_editor.ffmpeg_service.shutil.which", return_value="ffmpeg")
    @patch("ai_video_editor.ffmpeg_service.subprocess.run")
    def test_reports_ffmpeg_error(self, run_mock, _which_mock):
        run_mock.return_value = subprocess.CompletedProcess([], 1, "", "bad input")
        with tempfile.TemporaryDirectory() as folder:
            video = Path(folder, "clip.mp4")
            video.touch()
            with self.assertRaisesRegex(VideoProcessingError, "bad input"):
                trim_video(video, 40)


if __name__ == "__main__":
    unittest.main()
