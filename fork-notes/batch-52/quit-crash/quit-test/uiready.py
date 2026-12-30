"""Quit an empty Houdini from one chosen kind of callback. No renderer is involved."""
import os
import time

import hou
from PySide6 import QtCore

MODE = os.environ['QUIT_MODE']
LOG = os.path.join(os.environ['QUIT_RUN'], 'quit.log')


def note(text):
    with open(LOG, 'a') as log:
        log.write(f'{time.time():.3f} {text}\n')


def leave():
    note('quit requested')
    hou.hscript('quit -f')
    note('quit returned')


note(f'ready {MODE}')
if MODE == 'timer':
    # The old driver: quit runs inside Qt event delivery.
    QtCore.QTimer.singleShot(3000, leave)
else:
    # The present driver: quit runs from Houdini's own event loop.
    QtCore.QTimer.singleShot(3000, lambda: hou.ui.postEventCallback(leave))
