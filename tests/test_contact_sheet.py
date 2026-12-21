import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from contact_sheet import build_filter, escape_ffmpeg_path, main


class ContactSheetTests(unittest.TestCase):
    def test_escape_and_filter_builder(self) -> None:
        self.assertEqual(escape_ffmpeg_path(r"C:\Windows\Fonts\consolab.ttf"), r"C\:/Windows/Fonts/consolab.ttf")
        vf = build_filter(
            fps=0.5,
            width=240,
            cols=2,
            rows=2,
            padding=4,
            margin=6,
            bg_color="#000000",
            timestamp=False,
            font_path=None,
        )
        self.assertEqual(vf, "fps=0.5,scale=240:-2,tile=2x2:padding=4:margin=6:color=#000000")

    def test_end_to_end_sheet_generation(self) -> None:
        ffmpeg = shutil.which("ffmpeg")
        ffprobe = shutil.which("ffprobe")
        if not ffmpeg or not ffprobe:
            self.skipTest("ffmpeg/ffprobe not on PATH")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "sample.mp4"
            sheet = root / "sheet.jpg"

            subprocess.run(
                [
                    ffmpeg, "-y", "-v", "error",
                    "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30:duration=4",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    str(video),
                ],
                check=True,
            )
            rc = main([str(video), str(sheet), "--fps", "1", "--cols", "2", "--rows", "2", "--width", "200", "--padding", "8", "--margin", "8"])
            self.assertEqual(rc, 0)
            self.assertTrue(sheet.is_file())
            self.assertGreater(sheet.stat().st_size, 1000)

            meta = json.loads(
                subprocess.check_output(
                    [ffprobe, "-v", "error", "-show_entries", "stream=width,height", "-of", "json", str(sheet)],
                    text=True,
                )
            )
            stream = meta["streams"][0]
            # 2 cols * 200px + 1 padding (8) + 2 margins (16) = 424px
            self.assertEqual(stream["width"], 424)
            self.assertGreater(stream["height"], 200)


if __name__ == "__main__":
    unittest.main()
