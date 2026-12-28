import os,sys
if os.environ.get('LIVETEST'):
    sys.path.insert(0,os.environ['LIVETEST_DIR']); import livetest; livetest.start()
