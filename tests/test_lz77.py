
import unittest
from algorithms import lz77


class TestLZ77(unittest.TestCase):

    def test_repeated_text(self):
        data = b"ABCABCABCABC"
        tokens = lz77.compress(data)

        self.assertEqual(lz77.decompress(tokens), data)

    def test_empty_data(self):
        data = b""

        self.assertEqual(
            lz77.decompress(lz77.compress(data)), data
        )

    def test_single_byte(self):
        data = b"A"

        self.assertEqual(
            lz77.decompress(lz77.compress(data)), data
        )

    def test_without_repetition(self):
        data = b"ABCDEFGH"

        self.assertEqual(
            lz77.decompress(lz77.compress(data)), data
        )

    def test_binary_data(self):
        data = bytes(range(256)) * 2

        self.assertEqual(
            lz77.decompress(lz77.compress(data)), data
        )

    def test_overlapping_match(self):
        data = b"A" * 500

        self.assertEqual(
            lz77.decompress(lz77.compress(data)), data
        )

    def test_invalid_distance(self):
        with self.assertRaises(ValueError):
            lz77.decompress([("match", 5, 3)])


if __name__ == "__main__":
    unittest.main()
