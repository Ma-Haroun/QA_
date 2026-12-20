from pathlib import Path
from datetime import datetime
import shutil
from .database import get_conn

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"

def save_document(uploaded_file, title, category, academic_year, description):
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = Path(uploaded_file.name).name.replace(" ", "_")
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    stored_name = f"{stamp}_{safe_name}"
    destination = UPLOAD_DIR / stored_name
    with open(destination, "wb") as f:
        f.write(uploaded_file.getbuffer())
    with get_conn() as conn:
        conn.execute("""INSERT INTO documents
        (title, category, academic_year, description, original_name, stored_path, uploaded_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (title, category, academic_year, description, uploaded_file.name, str(destination.relative_to(BASE_DIR)),
         datetime.now().isoformat(timespec="seconds")))

def list_documents():
    import pandas as pd
    with get_conn() as conn:
        return pd.read_sql_query("SELECT * FROM documents ORDER BY uploaded_at DESC", conn)

def get_document_path(relative_path):
    return BASE_DIR / relative_path
