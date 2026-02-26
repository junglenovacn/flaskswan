import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from enterprise import create_app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
