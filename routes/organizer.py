from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort
from db import query, execute
from utils import role_required

organizer_bp = Blueprint("organizer", __name__, url_prefix="/organizer")

CATEGORIES = ["Technical", "Workshop", "Hackathon", "Seminar", "Coding Competition", "Cultural", "Sports", "Other"]


def get_my_event(event_id):
    """Return the event only if it belongs to the logged-in organizer."""
    event = query(
        "SELECT * FROM events WHERE event_id = %s AND organizer_id = %s",
        (event_id, session["user_id"]),
        one=True,
    )
    if not event:
        abort(404)
    return event


def read_form():
    try:
        capacity = int(request.form.get("max_capacity", 100))
    except ValueError:
        capacity = 100
    return {
        "title": request.form.get("title", "").strip(),
        "description": request.form.get("description", "").strip(),
        "category": request.form.get("category", "Other"),
        "event_date": request.form.get("event_date", ""),
        "event_time": request.form.get("event_time") or None,
        "venue": request.form.get("venue", "").strip(),
        "max_capacity": max(capacity, 1),
        "poster_url": request.form.get("poster_url", "").strip() or None,
    }


@organizer_bp.route("/dashboard")
@role_required("organizer")
def dashboard():
    events = query(
        "SELECT e.*, "
        "(SELECT COUNT(*) FROM registrations r "
        " WHERE r.event_id = e.event_id AND r.status = 'registered') AS reg_count "
        "FROM events e WHERE e.organizer_id = %s ORDER BY e.event_date DESC",
        (session["user_id"],),
    )
    return render_template("organizer_dashboard.html", events=events)


@organizer_bp.route("/events/new", methods=["GET", "POST"])
@role_required("organizer")
def new_event():
    if request.method == "POST":
        f = read_form()
        if not f["title"] or not f["event_date"] or not f["venue"]:
            flash("Title, date and venue are required.", "danger")
            return render_template("event_form.html", event=None, categories=CATEGORIES)

        execute(
            "INSERT INTO events (title, description, category, event_date, event_time, "
            "venue, max_capacity, poster_url, organizer_id) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (f["title"], f["description"], f["category"], f["event_date"], f["event_time"],
             f["venue"], f["max_capacity"], f["poster_url"], session["user_id"]),
        )
        flash("Event created! Students can see it now.", "success")
        return redirect(url_for("organizer.dashboard"))

    return render_template("event_form.html", event=None, categories=CATEGORIES)


@organizer_bp.route("/events/<int:event_id>/edit", methods=["GET", "POST"])
@role_required("organizer")
def edit_event(event_id):
    event = get_my_event(event_id)

    if request.method == "POST":
        f = read_form()
        if not f["title"] or not f["event_date"] or not f["venue"]:
            flash("Title, date and venue are required.", "danger")
            return render_template("event_form.html", event=event, categories=CATEGORIES)

        execute(
            "UPDATE events SET title=%s, description=%s, category=%s, event_date=%s, "
            "event_time=%s, venue=%s, max_capacity=%s, poster_url=%s "
            "WHERE event_id=%s",
            (f["title"], f["description"], f["category"], f["event_date"], f["event_time"],
             f["venue"], f["max_capacity"], f["poster_url"], event_id),
        )
        flash("Event updated.", "success")
        return redirect(url_for("organizer.dashboard"))

    return render_template("event_form.html", event=event, categories=CATEGORIES)


@organizer_bp.route("/events/<int:event_id>/delete", methods=["POST"])
@role_required("organizer")
def delete_event(event_id):
    get_my_event(event_id)
    execute("DELETE FROM events WHERE event_id = %s", (event_id,))
    flash("Event deleted.", "info")
    return redirect(url_for("organizer.dashboard"))


@organizer_bp.route("/events/<int:event_id>/participants")
@role_required("organizer")
def participants(event_id):
    event = get_my_event(event_id)
    people = query(
        "SELECT u.name, u.email, u.institute, r.registration_date, r.status "
        "FROM registrations r JOIN users u ON r.user_id = u.user_id "
        "WHERE r.event_id = %s ORDER BY r.registration_date",
        (event_id,),
    )
    return render_template("event_participants.html", event=event, people=people)