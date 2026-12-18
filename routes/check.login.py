from getpass import getpass
from werkzeug.security import check_password_hash
from db import connect

conn = connect()
with conn.cursor() as cur:
    cur.execute("SELECT user_id, name, email, role FROM users ORDER BY user_id")
    users = cur.fetchall()

    print("\nAll accounts in the database:")
    for u in users:
        print(f"  id={u['user_id']}  role={u['role']}  email={u['email']}  name={u['name']}")

    email = input("\nEmail you type on the login page: ").strip().lower()
    password = getpass("Password you type on the login page: ")

    cur.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cur.fetchone()
conn.close()

print()
if not user:
    print("RESULT: No account has this email. Copy an email from the list above.")
elif check_password_hash(user["password"], password):
    print("RESULT: Email and password are CORRECT. Role =", user["role"])
else:
    print("RESULT: Email found, but the password does NOT match.")