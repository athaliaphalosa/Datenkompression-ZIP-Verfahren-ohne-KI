
def compress(data, window_size=32768, max_length=258):
    tokens = []
    position = 0

    while position < len(data):
        best_length = 0
        best_distance = 0

        # Beginn des Suchfensters
        start = max(0, position - window_size)

        # Nach Wiederholungen im Suchfenster suchen
        for index in range(start, position):
            length = 0

            while (
                    position + length < len(data)
                    and length < max_length
                    and data[index + length] == data[position + length]
            ):
                length += 1

            if length > best_length:
                best_length = length
                best_distance = position - index

        # Wiederholungen ab drei Bytes ersetzen
        if best_length >= 3:
            tokens.append(("match", best_distance, best_length))
            position += best_length
        else:
            tokens.append(("literal", data[position]))
            position += 1

    return tokens


def decompress(tokens):
    result = bytearray()

    for token in tokens:
        if token[0] == "literal":
            result.append(token[1])

        elif token[0] == "match":
            distance = token[1]
            length = token[2]

            if distance <= 0 or distance > len(result):
                raise ValueError("Ungültige Distanz")

            # Zeichen aus bereits decodierten Daten kopieren
            for _ in range(length):
                result.append(result[-distance])

        else:
            raise ValueError("Unbekannter Token-Typ")

    return bytes(result)
