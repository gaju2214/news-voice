import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "space"))

from text_utils import normalize, split_chunks  # noqa: E402


class NormalizeTest(unittest.TestCase):
    def test_plain_number(self):
        self.assertEqual(normalize("21 लोग", "hi"), "इक्कीस लोग")
        self.assertEqual(normalize("21 जण", "mr"), "एकवीस जण")

    def test_devanagari_digits(self):
        self.assertEqual(normalize("२१ लोग", "hi"), "इक्कीस लोग")

    def test_indian_commas(self):
        self.assertEqual(normalize("1,00,000", "hi"), "एक लाख")

    def test_decimal(self):
        self.assertEqual(normalize("3.5", "hi"), "तीन दशमलव पाँच")
        self.assertEqual(normalize("3.5", "mr"), "तीन दशांश पाच")

    def test_percent_and_rupees(self):
        self.assertEqual(normalize("5%", "hi"), "पाँच प्रतिशत")
        self.assertEqual(normalize("5%", "mr"), "पाच टक्के")
        self.assertEqual(normalize("₹100", "hi"), "एक सौ रुपये")
        self.assertEqual(normalize("₹5 करोड़", "hi"), "पाँच करोड़ रुपये")

    def test_marathi_has_no_hindi_nukta(self):
        self.assertIn("हजार", normalize("2026", "mr"))
        self.assertNotIn("हज़ार", normalize("2026", "mr"))

    def test_long_and_leading_zero_numbers_read_digit_by_digit(self):
        self.assertEqual(normalize("05", "hi"), "शून्य पाँच")
        self.assertEqual(len(normalize("9876543210", "hi").split()), 10)

    def test_sentence_full_stop_is_kept(self):
        self.assertEqual(normalize("कुल 5.", "hi"), "कुल पाँच.")


class SplitChunksTest(unittest.TestCase):
    def test_short_text_is_one_chunk(self):
        self.assertEqual(split_chunks("नमस्ते। आप कैसे हैं?"), ["नमस्ते। आप कैसे हैं?"])

    def test_splits_on_sentence_ends(self):
        text = "पहला वाक्य। दूसरा वाक्य। तीसरा वाक्य।"
        self.assertEqual(
            split_chunks(text, limit=15),
            ["पहला वाक्य।", "दूसरा वाक्य।", "तीसरा वाक्य।"],
        )

    def test_very_long_sentence_is_split_on_words(self):
        chunks = split_chunks("शब्द " * 100, limit=50)
        self.assertTrue(all(len(c) <= 50 for c in chunks))
        self.assertEqual(" ".join(chunks).split(), ["शब्द"] * 100)

    def test_empty(self):
        self.assertEqual(split_chunks("   \n "), [])


if __name__ == "__main__":
    unittest.main()
