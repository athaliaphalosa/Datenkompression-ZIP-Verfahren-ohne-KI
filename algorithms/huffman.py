
import heapq
from collections import Counter
from itertools import count


# Ein Knoten im Huffman-Baum
class Node:
    def __init__(self, frequency, symbol=None, left=None, right=None):
        self.frequency = frequency
        self.symbol = symbol
        self.left = left
        self.right = right


# Huffman-Baum aufbauen
def build_tree(data):
    frequencies = Counter(data)
    queue = []
    order = count()

    for symbol, frequency in frequencies.items():
        node = Node(frequency, symbol)
        heapq.heappush(queue, (frequency, next(order), node))

    if not queue:
        return None

    while len(queue) > 1:
        freq1, _, left = heapq.heappop(queue)
        freq2, _, right = heapq.heappop(queue)

        parent = Node(freq1 + freq2, left=left, right=right)

        heapq.heappush(
            queue, (parent.frequency, next(order), parent)
        )

    return queue[0][2]


# Binaercodes aus dem Baum erzeugen
def build_codes(node, prefix="", codes=None):
    if codes is None:
        codes = {}

    if node is None:
        return codes

    if node.symbol is not None:
        codes[node.symbol] = prefix or "0"
    else:
        build_codes(node.left, prefix + "0", codes)
        build_codes(node.right, prefix + "1", codes)

    return codes


# Daten codieren
def compress(data):
    tree = build_tree(data)
    codes = build_codes(tree)

    encoded = "".join(codes[symbol] for symbol in data)

    return encoded, tree, codes


# Daten decodieren
def decompress(encoded, tree):
    if tree is None:
        if encoded:
            raise ValueError("Huffman-Baum fehlt")
        return []

    if tree.symbol is not None:
        if any(bit != "0" for bit in encoded):
            raise ValueError("Ungueltiger Code")
        return [tree.symbol] * len(encoded)

    result = []
    current = tree

    for bit in encoded:
        if bit == "0":
            current = current.left
        elif bit == "1":
            current = current.right
        else:
            raise ValueError("Ungueltiges Bit")

        if current.symbol is not None:
            result.append(current.symbol)
            current = tree

    if current is not tree:
        raise ValueError("Unvollstaendiger Huffman-Code")

    return result
