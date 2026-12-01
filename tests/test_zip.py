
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
        _, decoded = zip_codec.decompress(compressed)

        self.assertEqual(decoded, b"")

    def test_binary_file(self):
        data = bytes(range(256)) * 10

        compressed = zip_codec.compress(data, "binary.bin")
        _, decoded = zip_codec.decompress(compressed)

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

    def test_multiple_files(self):
        files = [
            ("text.txt", b"Hallo Welt"),
            ("binary.bin", bytes(range(256))),
            ("empty.txt", b"")
        ]

        compressed = zip_codec.compress_multiple(files)
        decoded = zip_codec.decompress_multiple(compressed)

        self.assertEqual(decoded, files)

    def test_multiple_file_names(self):
        files = [
            ("datei1.txt", b"ABC"),
            ("datei2.txt", b"DEF")
        ]

        compressed = zip_codec.compress_multiple(files)

        with zipfile.ZipFile(io.BytesIO(compressed)) as archive:
            self.assertEqual(
                archive.namelist(),
                ["datei1.txt", "datei2.txt"]
            )

    def test_invalid_zip(self):
        with self.assertRaises(zipfile.BadZipFile):
            zip_codec.decompress_multiple(b"Keine ZIP-Datei")


if __name__ == "__main__":
    unittest.main()
