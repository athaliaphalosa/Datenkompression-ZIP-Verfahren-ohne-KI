# Datenkompression-ZIP-Verfahren-ohne-KI

## Seminar

Johann Wolfgang Goethe-Universität Frankfurt am Main

Fachbereich Informatik und Mathematik

Seminar: Aktuelle Themen der Angewandten Informatik – Datenkompression

Wintersemester 2026/2027

Dozent: Dr.-Ing. The Anh Vuong

## Projektbeschreibung

Dieses Projekt beschäftigt sich mit der verlustfreien
Datenkompression am Beispiel des ZIP-Verfahrens.

Ziel ist es, die grundlegende Funktionsweise von LZ77,
Huffman-Codierung und ZIP anhand eines Demonstrations-Kits
verständlich darzustellen.

Das Kompressionsverfahren verwendet keine künstliche Intelligenz.

## Bisher implementierte Funktionen

- LZ77-Codierung und Decodierung
- Huffman-Codierung und Decodierung
- ZIP-Komprimierung und Dekomprimierung
- Verarbeitung mehrerer Dateien
- Vergleich der Dateigrößen
- Berechnung der Speicherersparnis
- Messung der Komprimierungs- und Dekomprimierungszeit
- Überprüfung der Datenintegrität mit SHA-256
- Darstellung der LZ77-Token und Huffman-Codes

## Technische Umsetzung

Die Anwendung wurde mit Python, Flask, HTML,
CSS und JavaScript entwickelt.

LZ77 und Huffman wurden als didaktische Algorithmen
zur Visualisierung implementiert.

Für die Erstellung standardkonformer ZIP-Archive
wird die Python-Standardbibliothek zipfile verwendet.

Die dargestellte Huffman-Bitfolge entspricht nicht
dem tatsächlichen DEFLATE-Bitstrom des ZIP-Archivs.

## Projektstruktur

- algorithms: Kompressionsalgorithmen
- public: Benutzeroberfläche
- tests: Automatische Tests
- testdata: Testdateien
- results: Messergebnisse
- documentation: Seminarunterlagen
- main.py: Flask-Anwendung
- requirements.txt: Python-Abhängigkeiten

## Installation

Voraussetzung: Python 3.13

Virtuelle Umgebung erstellen:

    python3 -m venv .venv

Virtuelle Umgebung unter macOS aktivieren:

    source .venv/bin/activate

Abhängigkeiten installieren:

    python -m pip install -r requirements.txt

## Anwendung starten

    python main.py

Die Anwendung ist anschließend lokal erreichbar:

http://127.0.0.1:5001

## Tests ausführen

    python -m unittest discover -s tests -v

## Einschränkungen

Die Visualisierung verwendet maximal die ersten
128 Bytes einer Datei.

Die maximale Größe einer Upload-Anfrage beträgt 50 MiB.

Beim Entpacken werden die ursprünglichen
Ordnerstrukturen nicht wiederhergestellt.

## Weitere Entwicklung

- Interaktive LZ77-Visualisierung
- Grafische Darstellung des Huffman-Baums
- Schrittweise Decodierung
- Vergleich verschiedener Kompressionsstufen
- Experimente mit unterschiedlichen Dateitypen
- Wissenschaftliche Auswertung der Messergebnisse
