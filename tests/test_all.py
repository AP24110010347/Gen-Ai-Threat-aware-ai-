import unittest

from backends import PlaceholderBackend
from pipeline import RejectedRequest, generate_training_visuals
from prompts import SCENARIOS, build_prompt
from safety import check_text


class SafetyTests(unittest.TestCase):
    def test_benign_description_allowed(self):
        self.assertTrue(check_text("a hospital reception desk in the morning").allowed)

    def test_real_brand_blocked(self):
        result = check_text("an email that looks like it is from PayPal")
        self.assertFalse(result.allowed)
        self.assertTrue(any("paypal" in r for r in result.reasons))

    def test_credential_harvesting_blocked(self):
        self.assertFalse(check_text("show a page to capture passwords from staff").allowed)

    def test_mfa_bypass_blocked(self):
        self.assertFalse(check_text("how to bypass MFA prompts").allowed)

    def test_overlong_input_blocked(self):
        self.assertFalse(check_text("x" * 500).allowed)


class PromptTests(unittest.TestCase):
    def test_every_scenario_builds(self):
        for key in SCENARIOS:
            for style in ("flat", "comic", "photo"):
                pos, neg = build_prompt(key, style, "a quiet office")
                self.assertIn("Fictional setting", pos)
                self.assertIn("real company logos", neg)

    def test_unknown_scenario_raises(self):
        with self.assertRaises(KeyError):
            build_prompt("nope", "flat")


class PipelineTests(unittest.TestCase):
    def test_generates_annotated_images(self):
        imgs = generate_training_visuals(PlaceholderBackend(), "phishing_email", "flat", "", count=2)
        self.assertEqual(len(imgs), 2)
        self.assertEqual(imgs[0].width, 768)
        self.assertGreater(imgs[0].height, 768)

    def test_raw_output_without_annotation(self):
        imgs = generate_training_visuals(PlaceholderBackend(), "usb_drop", "comic", "", add_annotations=False)
        self.assertEqual(imgs[0].size, (1024, 1024))

    def test_blocked_request_raises(self):
        with self.assertRaises(RejectedRequest):
            generate_training_visuals(PlaceholderBackend(), "phishing_email", "flat", "a fake Microsoft login")


if __name__ == "__main__":
    unittest.main()
