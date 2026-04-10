from flask import Blueprint, request, jsonify
from app import db
from app.models import Category, Task
from app.schemas import CategorySchema, TaskSchema

categories_bp = Blueprint("categories", __name__)
category_schema = CategorySchema()
categories_schema = CategorySchema(many=True)

@categories_bp.route("/categories", methods=["GET"])
def get_categories():
    categories = Category.query.all()
    result = []
    for category in categories:
        data = category_schema.dump(category)
        data["task_count"] = len(category.tasks)
        result.append(data)
    return jsonify({"categories": result}), 200

@categories_bp.route("/categories/<int:id>", methods=["GET"])
def get_category(id):
    category = Category.query.get(id)
    if not category:
        return jsonify({"error": "Category not found"}), 404
    data = category_schema.dump(category)
    data["tasks"] = [{"id": t.id, "title": t.title, "completed": t.completed} for t in category.tasks]
    return jsonify(data), 200

@categories_bp.route("/categories", methods=["POST"])
def create_category():
    errors = category_schema.validate(request.json)
    if errors:
        return jsonify({"errors": errors}), 400

    data = category_schema.load(request.json)

    existing = Category.query.filter_by(name=data["name"]).first()
    if existing:
        return jsonify({"errors": {"name": ["Category with this name already exists."]}}), 400

    category = Category(
        name=data["name"],
        color=data.get("color")
    )
    db.session.add(category)
    db.session.commit()
    return jsonify({"category": category_schema.dump(category)}), 201

@categories_bp.route("/categories/<int:id>", methods=["DELETE"])
def delete_category(id):
    category = Category.query.get(id)
    if not category:
        return jsonify({"error": "Category not found"}), 404
    if category.tasks:
        return jsonify({"error": "Cannot delete category with existing tasks. Move or delete tasks first."}), 400
    db.session.delete(category)
    db.session.commit()
    return jsonify({"message": "Category deleted"}), 200