"""Report RGB residual standard deviation and mean shift in linear space."""
import math
import re
import subprocess
import sys


def stats(*args):
    output = subprocess.run(['oiiotool', '--threads', '4', *args, '--printstats'],
                            capture_output=True, text=True, check=True).stdout

    def channels(label):
        values = [float(v) for v in re.search(label + r':\s*([^\n]+)', output)[1].split()[:3]]
        if len(values) != 3 or not all(map(math.isfinite, values)):
            raise ValueError(f'Invalid {label} for {args}')
        return values

    if any(channels('Stats NanCount') + channels('Stats InfCount')):
        raise ValueError(f'Non-finite RGB values for {args}')
    return channels('Stats Avg'), channels('Stats StdDev')


def format_channels(values, means, sign=''):
    return ' '.join(f'{100*x/abs(y):{sign}.2f}%' if y else f'{x:{sign}.7g}abs'
                    for x, y in zip(values, means))


ref = [sys.argv[1], '--ch', 'R,G,B']
means, _ = stats(*ref)
for picture in sys.argv[2:]:
    shift, deviation = stats(picture, '--ch', 'R,G,B', *ref, '--sub')
    print(f'{picture:26s} noise {format_channels(deviation, means)}   colour shift {format_channels(shift, means, "+")}')
