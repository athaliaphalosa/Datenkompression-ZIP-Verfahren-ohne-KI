
function showStatus(message, error = false) {
    const status = document.getElementById("status");

    status.textContent = message;
    status.className = error ? "error" : "success";
}


// Ausgewählte Dateien für die Übertragung vorbereiten
function getFormData() {
    const files = document.getElementById("fileInput").files;

    if (files.length === 0) {
        showStatus("Bitte zuerst Dateien auswählen.", true);
        return null;
    }

    const formData = new FormData();

    for (const file of files) {
        formData.append("files", file);
    }

    return formData;
}


// Text eines HTML-Elements ändern
function setText(id, value) {
    document.getElementById(id).textContent = value;
}


// Dateigröße lesbar darstellen
function formatSize(bytes) {
    if (bytes < 1024) {
        return bytes + " Bytes";
    }

    if (bytes < 1024 * 1024) {
        return (bytes / 1024).toFixed(2) + " KiB";
    }

    return (bytes / (1024 * 1024)).toFixed(2) + " MiB";
}


// Speicherersparnis darstellen
function formatSaving(value, originalSize) {
    if (originalSize === 0 || value === null) {
        return "Nicht definiert";
    }

    return value.toFixed(2) + " %";
}


// LZ77-Token beschriften
function tokenLabel(token) {
    if (token[0] === "literal") {
        return "Byte " + token[1];
    }

    return "(" + token[1] + ", " + token[2] + ")";
}


// Alle ausgewählten Dateien analysieren
async function analyzeFile() {
    const formData = getFormData();

    if (!formData) {
        return;
    }

    document.getElementById("results").hidden = true;
    document.getElementById("visualization").hidden = true;
    document.getElementById("comparison").hidden = true;

    showStatus("Dateien werden analysiert...");

    try {
        const response = await fetch("/api/analyze", {
            method: "POST",
            body: formData
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({}));

            throw new Error(
                error.error || "Analyse fehlgeschlagen."
            );
        }

        const data = await response.json();

        displayComparison(data);

        if (data.files.length > 0) {
            showFileDetails(data.files[0]);
        }

        showStatus(
            data.files.length + " Dateien erfolgreich analysiert."
        );

    } catch (error) {
        showStatus(error.message, true);
    }
}


// Vergleichstabelle erstellen
function displayComparison(data) {
    document.getElementById("comparison").hidden = false;

    const table = document.getElementById("comparisonTable");

    table.replaceChildren();

    for (const file of data.files) {
        const row = table.insertRow();

        row.insertCell().textContent = file.filename;

        row.insertCell().textContent =
            formatSize(file.original_size);

        row.insertCell().textContent =
            formatSize(file.compressed_size);

        row.insertCell().textContent =
            formatSaving(file.saving, file.original_size);

        const button = document.createElement("button");

        button.textContent = "Anzeigen";

        button.onclick = function () {
            showFileDetails(file);
        };

        row.insertCell().appendChild(button);
    }

    setText(
        "totalOriginal",
        "Originalgröße: " +
        formatSize(data.total_original_size)
    );

    setText(
        "totalCompressed",
        "ZIP-Größe: " +
        formatSize(data.total_compressed_size)
    );

    setText(
        "totalSaving",
        "Speicherersparnis: " +
        formatSaving(
            data.total_saving,
            data.total_original_size
        )
    );
}


// Details einer ausgewählten Datei anzeigen
function showFileDetails(file) {
    setText("selectedFile", file.filename);

    displayResults(file);
    displayVisualization(file);
}


// Ergebnisse der Komprimierung anzeigen
function displayResults(data) {
    document.getElementById("results").hidden = false;

    setText(
        "originalSize",
        formatSize(data.original_size)
    );

    setText(
        "zipSize",
        formatSize(data.compressed_size)
    );

    setText(
        "saving",
        formatSaving(data.saving, data.original_size)
    );

    // Größenvergleich der Original- und ZIP-Datei
    const maximum = Math.max(
        data.original_size,
        data.compressed_size,
        1
    );

    document.getElementById("originalBar").style.width =
        data.original_size / maximum * 100 + "%";

    document.getElementById("zipBar").style.width =
        data.compressed_size / maximum * 100 + "%";

    // Laufzeiten in Millisekunden
    setText(
        "compressionTime",
        "Komprimierungszeit: " +
        (data.compression_time * 1000).toFixed(3) + " ms"
    );

    setText(
        "decompressionTime",
        "Dekomprimierungszeit: " +
        (data.decompression_time * 1000).toFixed(3) + " ms"
    );

    // Original und decodierte Datei vergleichen
    setText(
        "integrity",
        data.identical
            ? "Original und decodierte Datei sind identisch."
            : "Fehler bei der Wiederherstellung."
    );

    document.getElementById("integrity").className =
        data.identical ? "success" : "error";

    // SHA-256-Prüfsummen
    setText("originalHash", data.original_hash);
    setText("decodedHash", data.decoded_hash);
}


// LZ77 und Huffman visualisieren
function displayVisualization(data) {
    document.getElementById("visualization").hidden = false;

    // Originaldaten im Hexadezimalformat
    const original = document.getElementById("originalBytes");

    original.replaceChildren();

    for (const byte of data.sample) {
        const element = document.createElement("span");

        element.className = "token";

        element.textContent =
            byte.toString(16).padStart(2, "0").toUpperCase();

        original.appendChild(element);
    }

    // LZ77-Token anzeigen
    const tokens = document.getElementById("lz77Tokens");

    tokens.replaceChildren();

    for (const token of data.tokens) {
        const element = document.createElement("span");

        element.className = token[0] === "match"
            ? "token match"
            : "token";

        element.textContent = tokenLabel(token);

        tokens.appendChild(element);
    }

    setText(
        "tokenCount",
        data.sample.length + " Bytes → " +
        data.lz77_count + " LZ77-Token"
    );

    // Huffman-Tabelle erstellen
    const table = document.getElementById("huffmanTable");

    table.replaceChildren();

    for (const item of data.huffman_codes) {
        const row = table.insertRow();

        row.insertCell().textContent =
            tokenLabel(item.symbol);

        row.insertCell().textContent =
            item.frequency;

        row.insertCell().textContent =
            item.code;
    }

    // Codierte Bitfolge anzeigen
    setText(
        "bitSequence",
        data.huffman_bits || "Keine Daten vorhanden"
    );

    // Ergebnis der Decodierung
    setText(
        "decodedSample",
        data.sample_identical
            ? "Der Datenausschnitt wurde verlustfrei wiederhergestellt."
            : "Fehler bei der Decodierung."
    );

    document.getElementById("decodedSample").className =
        data.sample_identical ? "success" : "error";
}


// Dateien komprimieren oder entpacken
async function downloadFile(action) {
    const formData = getFormData();

    if (!formData) {
        return;
    }

    const files = document.getElementById("fileInput").files;

    if (action === "decompress" && files.length !== 1) {
        showStatus(
            "Bitte genau eine ZIP-Datei zum Entpacken auswählen.",
            true
        );

        return;
    }

    showStatus(
        action === "compress"
            ? "ZIP-Archiv wird erstellt..."
            : "ZIP-Archiv wird entpackt..."
    );

    try {
        const response = await fetch("/api/" + action, {
            method: "POST",
            body: formData
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({}));

            throw new Error(
                error.error || "Verarbeitung fehlgeschlagen."
            );
        }

        if (action === "decompress") {
            const result = await response.json();

            for (const file of result.files) {
                const binary = atob(file.data);

                const bytes = Uint8Array.from(
                    binary,
                    character => character.charCodeAt(0)
                );

                const blob = new Blob([bytes]);

                saveBlob(blob, file.filename);
            }

            showStatus(
                result.files.length +
                " Dateien entpackt. Downloads wurden angefordert."
            );

        } else {
            const blob = await response.blob();

            saveBlob(blob, "komprimierte_dateien.zip");

            showStatus("ZIP-Archiv erfolgreich erstellt.");
        }

    } catch (error) {
        showStatus(error.message, true);
    }
}


// Datei im Browser herunterladen
function saveBlob(blob, filename) {
    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");

    link.href = url;
    link.download = filename;

    document.body.appendChild(link);

    link.click();
    link.remove();

    setTimeout(() => URL.revokeObjectURL(url), 1000);
}


// Alte Ergebnisse bei einer neuen Dateiauswahl ausblenden
document.getElementById("fileInput").addEventListener(
    "change",
    function () {
        document.getElementById("comparison").hidden = true;
        document.getElementById("results").hidden = true;
        document.getElementById("visualization").hidden = true;

        const count = this.files.length;

        showStatus(count + " Dateien ausgewählt.");
    }
);
