# add_user.py

import pymysql
from werkzeug.security import generate_password_hash
from config import DB_CONFIG

def add_user():
    # ---- Take Input ----
    username = input("Enter username: ").strip()
    password = input("Enter password: ").strip()

    # ---- Hash Password ----
    hashed_password = generate_password_hash(password)

    # ---- Connect DB ----
    db = pymysql.connect(**DB_CONFIG)
    cursor = db.cursor()

    try:
        # ---- Insert User ----
        cursor.execute("""
            INSERT INTO users (username, password)
            VALUES (%s, %s)
        """, (username, hashed_password))

        db.commit()
        print("✅ User added successfully!")

    except Exception as e:
        db.rollback()
        print("❌ Error:", e)

    finally:
        db.close()

if __name__ == "__main__":
    add_user()
