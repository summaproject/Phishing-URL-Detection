import os
import shutil
from pathlib import Path

# If running on Vercel, copy db_base.sqlite3 to /tmp/db.sqlite3 if not present
if os.environ.get("VERCEL"):
    base_dir = Path(__file__).resolve().parent.parent
    base_db = base_dir / "db_base.sqlite3"
    tmp_db = Path("/tmp/db.sqlite3")
    if base_db.exists() and not tmp_db.exists():
        try:
            shutil.copy(base_db, tmp_db)
            print("Successfully copied db_base.sqlite3 to /tmp/db.sqlite3")
        except Exception as e:
            print(f"Error copying database: {e}")

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Project.settings")

application = get_wsgi_application()
