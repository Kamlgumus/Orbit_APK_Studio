import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "build_android.py"

class BuilderInputTests(unittest.TestCase):
    def run_builder(self, archive: Path):
        return subprocess.run([sys.executable, str(SCRIPT), str(archive)], cwd=ROOT, text=True, capture_output=True)

    def test_rejects_path_traversal_before_extraction(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "evil.zip"
            with zipfile.ZipFile(archive, "w") as zf:
                zf.writestr("../outside.txt", "must not escape")
            result = self.run_builder(archive)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Güvensiz dosya yolu", result.stderr)
            self.assertFalse((ROOT / ".orbit-build-work" / "outside.txt").exists())

    def test_rejects_non_android_zip_with_clear_message(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "web.zip"
            with zipfile.ZipFile(archive, "w") as zf:
                zf.writestr("index.html", "<h1>Web</h1>")
            result = self.run_builder(archive)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Android Gradle projesi bulunamadı", result.stderr)

    def test_requires_exactly_one_project_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "two-projects.zip"
            with zipfile.ZipFile(archive, "w") as zf:
                zf.writestr("one/settings.gradle", "rootProject.name='one'")
                zf.writestr("two/settings.gradle", "rootProject.name='two'")
            result = self.run_builder(archive)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("birden fazla bağımsız", result.stderr)

if __name__ == "__main__":
    unittest.main(verbosity=2)
