import sqlite3
from pathlib import Path
DB_PATH = "data/guidelinesmx.db" 
def get_connection():
    return sqlite3.connect(DB_PATH)
def init_db