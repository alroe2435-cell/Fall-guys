import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import decompile_kudo_targets as module


class KudoMethodEvidenceTests(unittest.TestCase):
    def test_redacts_string_literals_and_credential_values(self):
        source = '''
        const string Endpoint = "https://private.example/api";
        const string Label = @"secret-value";
        var x = $"Bearer abc.def.ghi";
        var y = @$"token-value";
        api_key = "not-for-output";
        '''
        redacted = module.redact_literals(source)
        for secret in ("private.example", "secret-value", "abc.def.ghi", "token-value", "not-for-output"):
            self.assertNotIn(secret, redacted)
        self.assertIn("[REDACTED_STRING]", redacted)

    def test_decodes_possible_float_bit_patterns(self):
        decoded = module.decode_float_constants([
            "1088421888",
            "4636737291354636288",
            "100",
        ])
        self.assertIn(
            {"raw_bits": "1088421888", "encoding": "float32_bits", "possible_value": 7.0},
            decoded,
        )
        self.assertIn(
            {"raw_bits": "4636737291354636288", "encoding": "float64_bits", "possible_value": 100.0},
            decoded,
        )

    def test_extracts_method_shape_without_publishing_body_text(self):
        source = '''
        public static void UpdateRound(float now)
        {
            if (now > 2.0f)
            {
                Rigidbody.AddForce(Vector3.up * 4.5f);
                ApplyState("private-round-secret");
            }
            for (int i = 0; i < 3; i++)
            {
                ResetPlayer(i);
            }
        }
        '''
        result = module.summarize_type_source("KudoServer.SeeSaw", source)
        self.assertEqual(result["method_count_included"], 1)
        method = result["methods"][0]
        self.assertEqual(method["name"], "UpdateRound")
        self.assertIn("AddForce", method["call_names"])
        self.assertIn("ResetPlayer", method["call_names"])
        self.assertIn("Rigidbody.AddForce", method["member_references"])
        self.assertEqual(method["control_flow_shape"]["if"], 1)
        self.assertEqual(method["control_flow_shape"]["for"], 1)
        serialized = str(result)
        self.assertNotIn("private-round-secret", serialized)


if __name__ == "__main__":
    unittest.main()
