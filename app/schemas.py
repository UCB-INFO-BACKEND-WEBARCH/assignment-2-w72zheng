from marshmallow import Schema, fields, validate

class CategorySchema(Schema):
    id         = fields.Int(dump_only=True)
    name       = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    color      = fields.Str(load_default=None)
    task_count = fields.Int(dump_only=True)

class TaskSchema(Schema):
    id          = fields.Int(dump_only=True)
    title       = fields.Str(required=True, validate=validate.Length(min=1, max=100))
    description = fields.Str(load_default=None, validate=validate.Length(max=500))
    completed   = fields.Bool(load_default=False)
    due_date    = fields.DateTime(load_default=None, format="iso")
    category_id = fields.Int(load_default=None)
    category    = fields.Nested(CategorySchema, dump_only=True)
    created_at  = fields.DateTime(dump_only=True)
    updated_at  = fields.DateTime(dump_only=True)
