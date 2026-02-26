import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    import werkzeug
    print("werkzeug is available")
except ImportError:
    print("werkzeug is NOT available")

try:
    import flask
    print("flask is available")
except ImportError:
    print("flask is NOT available")
