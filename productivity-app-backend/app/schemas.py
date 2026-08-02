"""
Marshmallow Schemas for Productivity App
"""
from marshmallow import Schema, fields, validate, validates, ValidationError, validates_schema
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema
from app.models import User, Note
from app import db
import re

class UserSchema(SQLAlchemyAutoSchema):
    """Schema for User model"""
    
    class Meta:
        model = User
        load_instance = True
        include_relationships = True
        sqla_session = db.session
        exclude = ('password_hash',)
    
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    email = fields.Email(required=True)
    password = fields.Str(required=True, load_only=True, validate=validate.Length(min=8))
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    @validates('username')
    def validate_username(self, value):
        """Validate username format"""
        if not re.match(r'^[a-zA-Z0-9_]+$', value):
            raise ValidationError("Username can only contain letters, numbers, and underscores")
        return value
    
    @validates('password')
    def validate_password(self, value):
        """Validate password strength"""
        if len(value) < 8:
            raise ValidationError("Password must be at least 8 characters long")
        if not any(c.isupper() for c in value):
            raise ValidationError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in value):
            raise ValidationError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in value):
            raise ValidationError("Password must contain at least one number")
        return value


class LoginSchema(Schema):
    """Schema for login request"""
    username = fields.Str(required=True)
    password = fields.Str(required=True)


class NoteSchema(SQLAlchemyAutoSchema):
    """Schema for Note model"""
    
    class Meta:
        model = Note
        load_instance = True
        include_relationships = True
        sqla_session = db.session
        exclude = ('user',)
    
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    content = fields.Str(required=True, validate=validate.Length(min=1))
    category = fields.Str(validate=validate.OneOf([
        'General', 'Work', 'Personal', 'Ideas', 'Tasks', 'Other'
    ]), missing='General')
    is_archived = fields.Bool(missing=False)
    user_id = fields.Int(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    @validates('title')
    def validate_title(self, value):
        """Validate title"""
        if not value or len(value.strip()) < 1:
            raise ValidationError("Title cannot be empty")
        return value
    
    @validates('content')
    def validate_content(self, value):
        """Validate content"""
        if not value or len(value.strip()) < 1:
            raise ValidationError("Content cannot be empty")
        return value