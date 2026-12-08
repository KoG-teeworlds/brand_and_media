import subprocess
import sys
import unittest
from pathlib import Path

LOGO = Path(__file__).resolve().parent.parent / "brand" / "logo"

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "make_env_logos.py"


class EnvironmentLogos(unittest.TestCase):
    def test_committed_variants_match_the_generator(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_production_variants_are_the_original_logos(self):
        for name in ("short_black", "short_white", "long_black", "long_white"):
            original = (LOGO / f"logo_{name}.svg").read_bytes()
            generated = (LOGO / "env" / "production" / f"logo_{name}.svg").read_bytes()
            self.assertEqual(original, generated, name)


if __name__ == "__main__":
    unittest.main()
