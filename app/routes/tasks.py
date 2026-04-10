from flask import Blueprint, request, jsonify
from app import db
from app.models import Task, Category
from app.schemas import TaskSchema
from datetime import datetime, timezone, timedelta

tasks_bp = Blueprint("tasks", __name__)
task_schema = TaskSchema()
tasks_schema = TaskSchema(many=True)

@tasks_bp.route("/tasks", methods=["GET"])
def get_tasks():
    completed = request.args.get("completed")
    query = Task.query
    if completed is not None:
        completed_bool = completed.lower() == "true"
        query = query.filter_by(completed=completed_bool)
    tasks = query.all()
    return jsonify({"tasks": tasks_schema.dump(tasks)}), 200

@tasks_bp.route("/tasks/<int:id>", methods=["GET"])
def get_task(id):
    task = Task.query.get(id)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    return jsonify({"task": task_schema.dump(task)}), 200

@tasks_bp.route("/tasks", methods=["POST"])
def create_task():
    errors = task_schema.validate(request.json)
    if errors:
        return jsonify({"errors": errors}), 400

    data = task_schema.load(request.json)

    if data.get("category_id"):
        category = Category.query.get(data["category_id"])
        if not category:
            return jsonify({"errors": {"category_id": ["Category not found"]}}), 400

    task = Task(
        title=data["title"],
        description=data.get("description"),
        completed=data.get("completed", False),
        due_date=data.get("due_date"),
        category_id=data.get("category_id")
    )
    db.session.add(task)
    db.session.commit()

    notification_queued = False
    if task.due_date:
        now = datetime.now(timezone.utc)
        due = task.due_date.replace(tzinfo=timezone.utc)
        if now < due <= now + timedelta(hours=24):
            from app.jobs import send_notification
            from redis import Redis
            from rq import Queue
            q = Queue(connection=Redis())
            q.enqueue(send_notification, task.title)
            notification_queued = True

    return jsonify({"task": task_schema.dump(task), "notification_queued": notification_queued}), 201

@tasks_bp.route("/tasks/<int:id>", methods=["PUT"])
def update_task(id):
    task = Task.query.get(id)
    if not task:
        return jsonify({"error": "Task not found"}), 404

    errors = task_schema.validate(request.json, partial=True)
    if errors:
        return jsonify({"errors": errors}), 400

    data = task_schema.load(request.json, partial=True)

    if data.get("category_id"):
        category = Category.query.get(data["category_id"])
        if not category:
            return jsonify({"errors": {"category_id": ["Category not found"]}}), 400

    for key, value in data.items():
        setattr(task, key, value)

    db.session.commit()
    return jsonify({"task": task_schema.dump(task)}), 200

@tasks_bp.route("/tasks/<int:id>", methods=["DELETE"])
def delete_task(id):
    task = Task.query.get(id)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted"}), 200