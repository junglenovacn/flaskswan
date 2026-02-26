import sys
import os

base_dir = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(base_dir, 'src'))
sys.path.insert(0, os.path.join(base_dir, 'libs'))

from enterprise import create_app
from enterprise.db import get_db
from werkzeug.security import generate_password_hash

app = create_app()
with app.app_context():
    db = get_db()
    db.execute(
        "UPDATE user SET password = ? WHERE username = ?",
        (generate_password_hash('admin123'), 'admin')
    )
    db.commit()
    print("Admin password set to 'admin123'")
