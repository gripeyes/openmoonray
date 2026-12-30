"""This startup file is only installed into the scratch Houdini path."""
import os
import sys

if os.environ.get('VIS52_RUN'):
    sys.path.insert(0, os.environ['VIS52_DRIVER'])
    import visible_test
    visible_test.start()
