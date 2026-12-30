"""Generate the two aperture PNG inputs beside the staged RDLA scenes."""
import pathlib
import struct
import zlib

def write(path, width, height):
    def chunk(name, data):
        return struct.pack('>I', len(data)) + name + data + struct.pack('>I', zlib.crc32(name + data))
    stream = zlib.compressobj(5)
    compressed = bytearray()
    for y in range(height):
        if height // 8 <= y < height // 3:
            row = bytes([0] * (width // 7) + [255] * (width // 4))
        elif height // 2 <= y < 5 * height // 6:
            row = bytes([0] * (width // 2) + [160] * (width // 3))
        else:
            row = b''
        colors = (row + bytes(width - len(row)))
        compressed.extend(stream.compress(b'\0' + b''.join(bytes([v, v, v]) for v in colors)))
    compressed.extend(stream.flush())
    path.write_bytes(b'\x89PNG\r\n\x1a\n' +
                     chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) +
                     chunk(b'IDAT', compressed) + chunk(b'IEND', b''))
root = pathlib.Path(__file__).parent.resolve()
write(root / 'aperture-large.png', 4200, 4000)
write(root / 'aperture-normal.png', 420, 400)
