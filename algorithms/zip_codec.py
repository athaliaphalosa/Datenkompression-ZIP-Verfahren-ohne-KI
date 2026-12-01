
import io
import zipfile
import time
import hashlib


#Einzelne Datei komprimieren
def compress(data, filename="datei.txt", level=6):
    return compress_multiple([(filename, data)], level)


#Mehrere Dateien in einem ZIP Archiv speichern
def compress_multiple(files, level=6):
    buffer = io.BytesIO()

    with zipfile.ZipFile(
            buffer,
            mode="w",
            compression=zipfile.ZIP_DEFLATED,
            compresslevel=level
    ) as archive:

        for filename, data in files:
            archive.writestr(filename, data)

    return buffer.getvalue()


#Einzelne Datei aus einem ZIP Archiv lesen
def decompress(zip_data):
    files = decompress_multiple(zip_data)

    if len(files) != 1:
        raise ValueError("Das Archiv muss genau eine Datei enthalten.")

    return files[0]


#Mehrere Dateien aus einem ZIP Archiv glesen wird
def decompress_multiple(zip_data):
    buffer = io.BytesIO(zip_data)
    files = []

    with zipfile.ZipFile(buffer, mode="r") as archive:

        for entry in archive.infolist():

            if not entry.is_dir():
                data = archive.read(entry)
                files.append((entry.filename, data))

    return files


#Kompressionsergebnis einer Datei untersuchen
def analyze(data, filename="datei.txt", level=6):

    start = time.perf_counter()

    zip_data = compress(data, filename, level)

    compression_time = time.perf_counter() - start

    start = time.perf_counter()

    _, decoded = decompress(zip_data)

    decompression_time = time.perf_counter() - start

    original_size = len(data)
    compressed_size = len(zip_data)

    if original_size > 0:
        saving = (1 - compressed_size / original_size) * 100
    else:
        saving = 0

    return {
        "original_size": original_size,
        "compressed_size": compressed_size,
        "saving": round(saving, 2),
        "compression_time": compression_time,
        "decompression_time": decompression_time,
        "identical": data == decoded,
        "original_hash": hashlib.sha256(data).hexdigest(),
        "decoded_hash": hashlib.sha256(decoded).hexdigest()
    }
