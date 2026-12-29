"""Both forms are GF(2)-linear, so all 32 basis vectors suffice."""
from pathlib import Path
import unittest

class Sobol(unittest.TestCase):
    def test_native_second_dimension(self):
        path = Path(__file__).resolve().parents[3] / 'moonray/moonray/lib/rendering/rt/gpu/metal/native/NativeMath.h'
        body = path.read_text().split('inline uint sobolSecond(uint i)')[1].split('return reverse_bits(i);')[0]
        stages = [line.strip() for line in body.splitlines() if 'i ^=' in line]
        self.assertEqual(len(stages), 5)
        reference = 1 << 31
        for bit in range(32):
            value = 1 << bit
            for stage in stages:
                parts = stage.replace('(', '').replace(')', '').rstrip(';').split()
                self.assertEqual(parts[:4], ['i', '^=', 'i', '>>'])
                mask = 0xffffffff if len(parts) == 5 else int(parts[6].rstrip('u'), 16)
                value ^= (value >> int(parts[4])) & mask
            self.assertEqual(int(f'{value:032b}'[::-1], 2), reference)
            reference ^= reference >> 1

if __name__ == '__main__':
    unittest.main()
