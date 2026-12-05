"""Deterministic RGB diagrams for the localhost vision benchmark (stdlib only)."""
import struct
import zlib


def diagram(swapped=False):
    width, height = 768, 512
    red, blue = bytes((215, 24, 35)), bytes((24, 70, 224))
    left, right = (blue, red) if swapped else (red, blue)
    background = bytes((245, 246, 248))
    rows = []
    for y in range(height):
        row = bytearray(background * width)
        if 125 <= y < 385:
            row[80 * 3:330 * 3] = left * 250
            row[438 * 3:688 * 3] = right * 250
        rows.append(b'\0' + row)

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))

    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(b''.join(rows))) + chunk(b'IEND', b''))
