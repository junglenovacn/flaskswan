import sys
import os

base_dir = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(base_dir, 'src'))
sys.path.insert(0, os.path.join(base_dir, 'libs'))

from enterprise import create_app
from enterprise.db import init_db

app = create_app()
with app.app_context():
    init_db()
    print("Database initialized successfully!")
