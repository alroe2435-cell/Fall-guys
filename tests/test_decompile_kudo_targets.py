import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import decompile_kudo_targets as module


class KudoDecompilationRedactionTests(unittest.TestCase):
    def test_redacts_normal_verbatim_and_interpolated_strings(self):
        source = '''
        const string Endpoint = "https://private.example/api";
        const string Label = @"secret-value";
        var x = $"Bearer abc.def.ghi";
        var y = @$"token-value";
        '''
        sanitized = module.sanitize_source(source)
        for secret in ("private.example", "secret-value", "abc.def.ghi", "token-value"):
            self.assertNotIn(secret, sanitized)
        self.assertIn("[REDACTED_STRING]", sanitized)

    def test_redacts_byte_arrays_and_credential_assignments(self):
        source = 'var data = new byte[] { 1, 2, 3, 4 }; api_key = "not-for-output";'
        sanitized = module.sanitize_source(source)
        self.assertNotIn("1, 2, 3, 4", sanitized)
        self.assertNotIn("not-for-output", sanitized)
        self.assertIn("REDACTED", sanitized)


if __name__ == "__main__":
    unittest.main()
