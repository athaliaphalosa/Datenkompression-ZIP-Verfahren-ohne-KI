
import unittest
import io
import zipfile

from algorithms import zip_codec


class TestZIP(unittest.TestCase):

    def test_compression(self):
        data = b"ABCABCABCABC" * 100

        compressed = zip_codec.compress(data, "test.txt")
        filename, decoded = zip_codec.decompress(compressed)

        self.assertEqual(filename, "test.txt")
        self.assertEqual(decoded, data)

    def test_empty_file(self):
        compressed = zip_codec.compress(b"", "empty.txt")
        filename, decoded = zip_codec.decompress(compressed)

        self.assertEqual(decoded, b"")

    def test_binary_file(self):
        data = bytes(range(256)) * 10

        compressed = zip_codec.compress(data, "binary.bin")
        filename, decoded = zip_codec.decompress(compressed)

        self.assertEqual(decoded, data)

    def test_valid_zip_format(self):
        compressed = zip_codec.compress(b"Hallo Welt")

        self.assertTrue(
            zipfile.is_zipfile(io.BytesIO(compressed))
        )

    def test_integrity(self):
        result = zip_codec.analyze(b"ABC" * 1000)

        self.assertTrue(result["identical"])

        self.assertEqual(
            result["original_hash"],
            result["decoded_hash"]
        )

    def test_compression_saving(self):
        result = zip_codec.analyze(b"A" * 10000)

        self.assertGreater(result["saving"], 0)


if __name__ == "__main__":
    unittest.main()
