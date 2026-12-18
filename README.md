# EventEase: Smart Event Management System

EventEase is a web platform where **event organizers** publish events and **students** discover them, filter by institute, and register in one click. It replaces scattered WhatsApp messages and Google Forms with a single place for college festivals, workshops, hackathons, seminars and competitions.

**Live demo:** [https://YOUR-APP.onrender.com](https://eventease-gzxb.onrender.com)
*(Hosted on a free plan, so the first load after a quiet period can take about a minute.)*

---

## Features

### Organizer
- Sign up and log in as an organizer
- Create, edit and delete events (title, category, date, time, venue, capacity, poster link)
- See how many students registered for each event
- View the full participant list of each event

### Participant (Student)
- Sign up and log in with the institute name
- Personal dashboard showing events from **their own institute**, with a switch to **all institutes**
- Search events by title or category
- Register for an event or cancel the registration
- "My Registrations" page with all joined events
- Seat limit check and past-event check

### General
- Role-based access (organizer and participant pages are protected)
- Passwords stored as secure hashes
- Responsive design with Bootstrap

---

## Tech stack

| Part | Technology |
|---|---|
| Backend | Python, Flask |
| Database | TiDB Cloud (MySQL compatible), PyMySQL |
| Frontend | HTML, Jinja2 templates, Bootstrap 5 |
| Deployment | Render, Gunicorn |

---

## Project structure

```
EventEase/
├── app.py                 # App entry point and home page
├── config.py              # Settings read from environment variables
├── db.py                  # Database connection and helpers
├── utils.py               # Login and role protection
├── reset_db.py            # Creates the database tables
├── requirements.txt
├── .env.example           # Template for your own .env file
├── routes/
│   ├── auth.py            # Signup, login, logout
│   ├── organizer.py       # Event management
│   └── participant.py     # Dashboard, register, cancel
└── templates/             # HTML pages
```

---

## Database tables

`users`, `events`, `registrations`, `attendance`, `feedback`

---

## Run it on your computer

1. **Clone the project**
   ```bash
   git clone https://github.com/samuj6/EventEase.git
   cd EventEase
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
   (On Mac/Linux: `source venv/bin/activate`)

3. **Install the packages**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create your `.env` file**
   Copy `.env.example` to a new file named `.env` and fill in your own database details (a free TiDB Cloud cluster works).

5. **Create the tables**
   ```bash
   python reset_db.py
   ```
   Type `YES` when asked. This creates the EventEase tables (and deletes them first if they already exist).

6. **Start the app**
   ```bash
   python app.py
   ```
   Open http://127.0.0.1:5000

---

## How it works

1. An organizer registers, logs in and adds an event.
2. The event appears immediately on the dashboards of students.
3. A student sees events from their own institute, or switches to all institutes.
4. The student registers, and the organizer sees the student in the participant list.

---

## Future improvements

- Attendance marking (manual or QR code)
- Downloadable PDF participation certificates
- Feedback and ratings after events
- Email notifications and reminders
- Institute dropdown list instead of free text

---

## Author

**Samruddhi Jadhav**
GitHub: [samuj6](https://github.com/samuj6)
