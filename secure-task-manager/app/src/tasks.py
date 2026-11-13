from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from .database import db
from .models import Task

tasks_bp = Blueprint("tasks", __name__)

VALID_STATUSES = {"pending", "in-progress", "completed"}


@tasks_bp.route("/tasks", methods=["GET"])
@jwt_required()
def get_tasks():
    user_id = int(get_jwt_identity())

    tasks = Task.query.filter_by(user_id=user_id).all()

    return jsonify({"tasks": [task.to_dict() for task in tasks]}), 200


@tasks_bp.route("/tasks", methods=["POST"])
@jwt_required()
def create_task():
    user_id = int(get_jwt_identity())
    data = request.get_json(silent=True) or {}

    title = data.get("title", "").strip()
    description = data.get("description", "")
    status = data.get("status", "pending")

    if not title:
        return jsonify({"error": "Title is required"}), 400

    if status not in VALID_STATUSES:
        return jsonify({"error": "Invalid status"}), 400

    task = Task(
        title=title,
        description=description,
        status=status,
        user_id=user_id
    )

    db.session.add(task)
    db.session.commit()

    return jsonify(task.to_dict()), 201


@tasks_bp.route("/tasks/<int:task_id>", methods=["PUT"])
@jwt_required()
def update_task(task_id):
    user_id = int(get_jwt_identity())

    task = Task.query.filter_by(id=task_id, user_id=user_id).first()

    if not task:
        return jsonify({"error": "Task not found"}), 404

    data = request.get_json(silent=True) or {}

    title = data.get("title", task.title)
    description = data.get("description", task.description)
    status = data.get("status", task.status)

    if status not in VALID_STATUSES:
        return jsonify({"error": "Invalid status"}), 400

    task.title = title
    task.description = description
    task.status = status

    db.session.commit()

    return jsonify(task.to_dict()), 200


@tasks_bp.route("/tasks/<int:task_id>", methods=["DELETE"])
@jwt_required()
def delete_task(task_id):
    user_id = int(get_jwt_identity())

    task = Task.query.filter_by(id=task_id, user_id=user_id).first()

    if not task:
        return jsonify({"error": "Task not found"}), 404

    db.session.delete(task)
    db.session.commit()

    return jsonify({"message": "Task deleted successfully"}), 200
