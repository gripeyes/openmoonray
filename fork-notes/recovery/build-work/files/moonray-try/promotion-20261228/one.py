import re,runpy,sys
s=open('verify-normal.py').read()
a=s.index("with (root/'normal-houdini.log')"); b=s.index("for mode in")
s=s[:a]+s[b:]; s=s.replace("__file__","'"+__import__('os').path.abspath('verify-normal.py')+"'"); exec(compile(s,'v','exec'))
