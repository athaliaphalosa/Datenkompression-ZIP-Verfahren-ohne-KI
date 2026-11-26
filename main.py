
from flask import Flask, request, jsonify, send_file
from algorithms import lz77, huffman, zip_codec
from collections import Counter
from pathlib import Path
from werkzeug.utils import secure_filename

import io
import zipfile
import base64
import zlib


app = Flask(__name__, static_folder="public", static_url_path="")

# Maximale Größe einer Upload-Anfrage: 50 MiB
MAX_SIZE = 50 * 1024 * 1024

app.config["MAX_CONTENT_LENGTH"] = MAX_SIZE


# Startseite
@app.route("/")
def index():
    return app.send_static_file("index.html")


# Doppelte Dateinamen vermeiden
def unique_filename(filename, used_names):
    filename = secure_filename(filename) or "datei.bin"

    path = Path(filename)
    number = 1

    while filename in used_names:
        filename = f"{path.stem}_{number}{path.suffix}"
        number += 1

    used_names.add(filename)

    return filename


# Hochgeladene Dateien einlesen
def read_files():
    uploads = request.files.getlist("files")
    files = []
    used_names = set()

    for file in uploads:
        filename = unique_filename(
            file.filename or "",
            used_names
        )

        files.append((filename, file.read()))

    return files


# Fehler bei zu großen Uploads
@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "error": "Die maximale Upload-Größe beträgt 50 MiB."
    }), 413


# Einzelne Datei analysieren
def analyze_single(filename, data):
    result = zip_codec.analyze(data, filename)

    result["filename"] = filename

    # Datenausschnitt für die Visualisierung
    sample = data[:128]

    # LZ77-Codierung
    tokens = lz77.compress(sample)

    # Huffman-Codierung der LZ77-Token
    encoded, tree, codes = huffman.compress(tokens)

    frequencies = Counter(tokens)

    result["sample"] = list(sample)
    result["tokens"] = tokens
    result["lz77_count"] = len(tokens)

    result["huffman_bits"] = encoded

    result["huffman_codes"] = [
        {
            "symbol": list(symbol),
            "code": code,
            "frequency": frequencies[symbol]
        }
        for symbol, code in codes.items()
    ]

    # Huffman- und LZ77-Decodierung
    decoded_tokens = huffman.decompress(encoded, tree)

    decoded_sample = lz77.decompress(decoded_tokens)

    result["sample_identical"] = decoded_sample == sample

    return result


# Alle ausgewählten Dateien analysieren
@app.route("/api/analyze", methods=["POST"])
def analyze():
    files = read_files()

    if not files:
        return jsonify({
            "error": "Keine Dateien ausgewählt."
        }), 400

    results = []

    for filename, data in files:
        result = analyze_single(filename, data)
        results.append(result)

    # Gesamtgröße der Originaldateien
    original_size = sum(
        len(data) for _, data in files
    )

    # Gemeinsames ZIP-Archiv erstellen
    archive = zip_codec.compress_multiple(files)

    compressed_size = len(archive)

    if original_size > 0:
        saving = (
                         1 - compressed_size / original_size
                 ) * 100
    else:
        saving = None

    return jsonify({
        "files": results,
        "total_original_size": original_size,
        "total_compressed_size": compressed_size,
        "total_saving": saving
    })


# ZIP-Datei zum Download bereitstellen
@app.route("/api/compress", methods=["POST"])
def compress():
    files = read_files()

    if not files:
        return jsonify({
            "error": "Keine Dateien ausgewählt."
        }), 400

    compressed = zip_codec.compress_multiple(files)

    return send_file(
        io.BytesIO(compressed),
        mimetype="application/zip",
        as_attachment=True,
        download_name="komprimierte_dateien.zip"
    )


# ZIP-Datei entpacken
@app.route("/api/decompress", methods=["POST"])
def decompress():
    uploads = request.files.getlist("files")

    if len(uploads) != 1:
        return jsonify({
            "error": "Bitte genau eine ZIP-Datei auswählen."
        }), 400

    try:
        buffer = io.BytesIO(uploads[0].read())

        with zipfile.ZipFile(buffer) as archive:

            entries = [
                entry for entry in archive.infolist()
                if not entry.is_dir()
            ]

            total_size = sum(
                entry.file_size for entry in entries
            )

            if total_size > MAX_SIZE:
                return jsonify({
                    "error": "Entpackte Dateien sind zu groß."
                }), 400

            files = []
            used_names = set()

            for entry in entries:
                data = archive.read(entry)

                filename = unique_filename(
                    Path(entry.filename).name,
                    used_names
                )

                files.append({
                    "filename": filename,
                    "data": base64.b64encode(data).decode("ascii")
                })

        return jsonify({"files": files})

    except (
            zipfile.BadZipFile,
            RuntimeError,
            NotImplementedError,
            zlib.error
    ):
        return jsonify({
            "error": "Ungültige oder nicht unterstützte ZIP-Datei."
        }), 400


if __name__ == "__main__":
    app.run(debug=True, port=5001)
