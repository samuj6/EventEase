from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, abort
from db import query, execute
from utils import role_required

participant_bp = Blueprint("participant", __name__)


def count_registered(event_id):
    row = query(
        "SELECT COUNT(*) AS c FROM registrations WHERE event_id = %s AND status = 'registered'",
        (event_id,),
        one=True,
    )
    return row["c"]


@participant_bp.route("/dashboard")
@role_required("participant")
def dashboard():
    scope = request.args.get("scope", "mine")   # "mine" or "all"
    search = request.args.get("q", "").strip()
    institute = (session.get("institute") or "").strip()

    sql = (
        "SELECT e.*, u.institute, "
        "(SELECT COUNT(*) FROM registrations r WHERE r.event_id = e.event_id "
        " AND r.user_id = %s AND r.status = 'registered') AS is_registered "
        "FROM events e JOIN users u ON e.organizer_id = u.user_id "
        "WHERE e.status = 'approved' AND e.event_date >= CURDATE() "
    )
    args = [session["user_id"]]

    if scope == "mine":
        sql += "AND LOWER(TRIM(u.institute)) = LOWER(TRIM(%s)) "
        args.append(institute)

    if search:
        sql += "AND (e.title LIKE %s OR e.category LIKE %s) "
        like = f"%{search}%"
        args += [like, like]

    sql += "ORDER BY e.event_date"
    events = query(sql, tuple(args))

    return render_template(
        "participant_dashboard.html",
        events=events,
        scope=scope,
        search=search,
        institute=institute,
    )


@participant_bp.route("/event/<int:event_id>")
def event_detail(event_id):
    event = query(
        "SELECT e.*, u.name AS organizer_name, u.institute "
        "FROM events e JOIN users u ON e.organizer_id = u.user_id "
        "WHERE e.event_id = %s",
        (event_id,),
        one=True,
    )
    if not event:
        abort(404)

    is_owner = session.get("user_id") == event["organizer_id"]
    is_admin = session.get("role") == "admin"
    if event["status"] != "approved" and not (is_owner or is_admin):
        abort(404)

    registration = None
    if session.get("role") == "participant":
        registration = query(
            "SELECT * FROM registrations WHERE user_id = %s AND event_id = %s",
            (session["user_id"], event_id),
            one=True,
        )

    registered_count = count_registered(event_id)
    return render_template(
        "event_detail.html",
        event=event,
        registration=registration,
        registered_count=registered_count,
        is_full=registered_count >= event["max_capacity"],
        is_past=event["event_date"] < date.today(),
    )


@participant_bp.route("/event/<int:event_id>/register", methods=["POST"])
@role_required("participant")
def register_event(event_id):
    event = query(
        "SELECT * FROM events WHERE event_id = %s AND status = 'approved'",
        (event_id,),
        one=True,
    )
    if not event:
        abort(404)

    if event["event_date"] < date.today():
        flash("This event has already happened.", "danger")
        return redirect(url_for("participant.event_detail", event_id=event_id))

    existing = query(
        "SELECT * FROM registrations WHERE user_id = %s AND event_id = %s",
        (session["user_id"], event_id),
        one=True,
    )
    if existing and existing["status"] == "registered":
        flash("You are already registered for this event.", "info")
        return redirect(url_for("participant.event_detail", event_id=event_id))

    if count_registered(event_id) >= event["max_capacity"]:
        flash("Sorry, this event is full.", "danger")
        return redirect(url_for("participant.event_detail", event_id=event_id))

    if existing:
        execute(
            "UPDATE registrations SET status = 'registered' WHERE registration_id = %s",
            (existing["registration_id"],),
        )
    else:
        execute(
            "INSERT INTO registrations (user_id, event_id) VALUES (%s, %s)",
            (session["user_id"], event_id),
        )

    flash("You are registered. See you at the event!", "success")
    return redirect(url_for("participant.event_detail", event_id=event_id))


@participant_bp.route("/event/<int:event_id>/cancel", methods=["POST"])
@role_required("participant")
def cancel_registration(event_id):
    execute(
        "UPDATE registrations SET status = 'cancelled' WHERE user_id = %s AND event_id = %s",
        (session["user_id"], event_id),
    )
    flash("Your registration has been cancelled.", "info")
    return redirect(url_for("participant.event_detail", event_id=event_id))


@participant_bp.route("/my-registrations")
@role_required("participant")
def my_events():
    events = query(
        "SELECT e.*, u.institute, r.status AS reg_status, r.registration_date "
        "FROM registrations r "
        "JOIN events e ON r.event_id = e.event_id "
        "JOIN users u ON e.organizer_id = u.user_id "
        "WHERE r.user_id = %s ORDER BY e.event_date DESC",
        (session["user_id"],),
    )
    return render_template("my_events.html", events=events)