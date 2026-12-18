from db import connect

print("This will DELETE all EventEase data:")
print("users, events, registrations, attendance, feedback")
print("(Other tables in your TiDB database are NOT touched.)\n")

answer = input("Type YES (capital letters) to continue: ").strip()
if answer != "YES":
    print("Cancelled. Nothing was deleted.")
    raise SystemExit

DROP = [
    "DROP TABLE IF EXISTS attendance",
    "DROP TABLE IF EXISTS feedback",
    "DROP TABLE IF EXISTS registrations",
    "DROP TABLE IF EXISTS events",
    "DROP TABLE IF EXISTS users",
]

CREATE = [
    """
    CREATE TABLE users (
        user_id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(120) NOT NULL UNIQUE,
        password VARCHAR(255) NOT NULL,
        role ENUM('participant', 'organizer') NOT NULL DEFAULT 'participant',
        institute VARCHAR(150),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE events (
        event_id INT AUTO_INCREMENT PRIMARY KEY,
        title VARCHAR(150) NOT NULL,
        description TEXT,
        category VARCHAR(50),
        event_date DATE NOT NULL,
        event_time TIME,
        venue VARCHAR(150),
        max_capacity INT DEFAULT 100,
        poster_url VARCHAR(500),
        organizer_id INT NOT NULL,
        status ENUM('approved', 'pending', 'rejected') NOT NULL DEFAULT 'approved',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (organizer_id) REFERENCES users(user_id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE registrations (
        registration_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        event_id INT NOT NULL,
        registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        status ENUM('registered', 'cancelled') NOT NULL DEFAULT 'registered',
        UNIQUE (user_id, event_id),
        FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
        FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE attendance (
        attendance_id INT AUTO_INCREMENT PRIMARY KEY,
        registration_id INT NOT NULL UNIQUE,
        attendance_status ENUM('present', 'absent') NOT NULL DEFAULT 'absent',
        FOREIGN KEY (registration_id) REFERENCES registrations(registration_id) ON DELETE CASCADE
    )
    """,
    """
    CREATE TABLE feedback (
        feedback_id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL,
        event_id INT NOT NULL,
        rating TINYINT NOT NULL,
        comment TEXT,
        UNIQUE (user_id, event_id),
        FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
        FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE
    )
    """,
]

conn = connect()
with conn.cursor() as cur:
    for stmt in DROP:
        cur.execute(stmt)
        print("Deleted:", stmt.replace("DROP TABLE IF EXISTS ", ""))
    for stmt in CREATE:
        cur.execute(stmt)
        print("Created:", stmt.split("(")[0].replace("CREATE TABLE", "").strip())
conn.close()

print("\nAll done! The database is clean and ready.")