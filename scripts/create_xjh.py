import mysql.connector
import hashlib
import secrets

conn = mysql.connector.connect(host='127.0.0.1', port=3306, user='root', password='072888', database='xjh')
cur = conn.cursor()
try:
    cur.execute("ALTER TABLE users MODIFY role ENUM('admin','analyst','approver') NOT NULL DEFAULT 'analyst'")
    conn.commit()
    print('ensured role enum includes approver')
except Exception as e:
    print('alter table warning or skipped:', e)
username = 'xjh'
email = 'xjh@example.com'
password = '123456'
salt = secrets.token_hex(16)
digest = hashlib.sha256(f"{salt}:{password}".encode('utf-8')).hexdigest()
password_hash = f"{salt}${digest}"
try:
    cur.execute("SELECT COUNT(*) FROM users WHERE username=%s", (username,))
    if cur.fetchone()[0] == 0:
        cur.execute("INSERT INTO users (username,email,password_hash,role) VALUES (%s,%s,%s,%s)", (username, email, password_hash, 'approver'))
        conn.commit()
        print('inserted id', cur.lastrowid)
    else:
        print('user exists')
except Exception as e:
    print('error', e)
finally:
    cur.close()
    conn.close()
