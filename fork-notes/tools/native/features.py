"""Prints the feature keys that precompile_gpu.sh makes programs for. Reads the names from NativeTypes.h."""
import re
import sys

text = open(sys.argv[1]).read()
bits = {}
for name, one, shift in re.findall(r'((?:FEATURE|EXTRA)_\w+)\s*=\s*(1u?)\s*<<\s*(\d+)', text):
    bits[name] = 1 << (int(shift) + (32 if name.startswith('EXTRA') else 0))


def key(names, prefix='FEATURE_'):
    return sum(bits[prefix + name] for name in names.split())


# Large sets take many minutes, so these are several small ones. Any scene inside one of them starts at once.
usual = 'GLASS COAT FUZZ SURFACE_EXTRAS LIGHT_EXTRAS MAP_PROGRAMS OUTPUTS'
fog = key('MEDIA CONVEX_MEDIA', 'EXTRA_')
sets = [
    key(usual),                                         # metals, glass, coats, fabrics, maps and light filters
    key(usual) | fog,
    key(usual + ' WALK'),                               # skin, wax
    key('LAYERS GLASS COAT FUZZ WALK SURFACE_EXTRAS MAP_PROGRAMS OUTPUTS LEGACY_LAYERS FLAKES'),  # physical layers, flakes
]
print(','.join(map(str, sets)))
