from flask import Flask, render_template, request
from config import Config
from db import close_db, query
from routes.auth import auth_bp
from routes.organizer import organizer_bp
from routes.participant import participant_bp

app = Flask(__name__)
app.config.from_object(Config)

app.teardown_appcontext(close_db)
app.register_blueprint(auth_bp)
app.register_blueprint(organizer_bp)
app.register_blueprint(participant_bp)


@app.route("/")
def index():
    search = request.args.get("q", "").strip()
    sql = (
        "SELECT e.*, u.institute, u.name AS organizer_name "
        "FROM events e JOIN users u ON e.organizer_id = u.user_id "
        "WHERE e.status = 'approved' AND e.event_date >= CURDATE() "
    )
    args = []
    if search:
        sql += "AND (e.title LIKE %s OR u.institute LIKE %s OR e.category LIKE %s) "
        like = f"%{search}%"
        args = [like, like, like]
    sql += "ORDER BY e.event_date"

    events = query(sql, tuple(args))
    return render_template("index.html", events=events, search=search)


if __name__ == "__main__":
    app.run(debug=True)