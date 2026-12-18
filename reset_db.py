import os

db_file = 'db.sqlite3'
if os.path.exists(db_file):
    try:
        os.remove(db_file)
        print("db.sqlite3 has been deleted to allow a fresh schema sync.")
    except Exception as e:
        print(f"Error removing db.sqlite3: {e}")
else:
    print("db.sqlite3 does not exist.")
