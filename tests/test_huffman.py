
import unittest
from algorithms import huffman


class TestHuffman(unittest.TestCase):

    def check_data(self, data):
        encoded, tree, codes = huffman.compress(data)
        decoded = bytes(huffman.decompress(encoded, tree))

        self.assertEqual(decoded, data)

    def test_text(self):
        self.check_data(b"BANANA")

    def test_empty_data(self):
        self.check_data(b"")

    def test_single_symbol(self):
        self.check_data(b"AAAAAAAAAA")

    def test_binary_data(self):
        self.check_data(bytes(range(256)))

    def test_unicode_text(self):
        self.check_data("Hallo Welt, Grüße aus Frankfurt".encode("utf-8"))

    def test_bit_length(self):
        encoded, tree, codes = huffman.compress(b"BANANA")

        self.assertEqual(len(encoded), 9)


if __name__ == "__main__":
    unittest.main()
