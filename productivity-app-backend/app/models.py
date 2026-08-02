"""
Database Models for Productivity App
"""
from app import db
from datetime import datetime
from sqlalchemy.orm import validates
from sqlalchemy import CheckConstraint, UniqueConstraint
import re

class User(db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False, unique=True)
    email = db.Column(db.String(120), nullable=False, unique=True)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    notes = db.relationship('Note', back_populates='user', cascade='all, delete-orphan')
    
    # Table Constraints
    __table_args__ = (
        UniqueConstraint('username', name='unique_username'),
        UniqueConstraint('email', name='unique_email'),
        CheckConstraint('LENGTH(username) >= 3', name='check_username_length'),
        CheckConstraint('LENGTH(username) <= 80', name='check_username_max_length'),
    )
    
    @validates('username')
    def validate_username(self, key, username):
        """Validate username"""
        if not username or len(username.strip()) < 3:
            raise ValueError("Username must be at least 3 characters long")
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            raise ValueError("Username can only contain letters, numbers, and underscores")
        return username.strip()
    
    @validates('email')
    def validate_email(self, key, email):
        """Validate email format"""
        if not email or '@' not in email or '.' not in email:
            raise ValueError("Invalid email address")
        return email.strip().lower()
    
    def set_password(self, password):
        """Hash and set password"""
        from app import bcrypt
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        """Check if password matches hash"""
        from app import bcrypt
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<User {self.username}>'


class Note(db.Model):
    """Note model - user-owned resource"""
    __tablename__ = 'notes'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default='General')
    is_archived = db.Column(db.Boolean, default=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', back_populates='notes')
    
    # Table Constraints
    __table_args__ = (
        CheckConstraint('LENGTH(title) >= 1', name='check_title_not_empty'),
        CheckConstraint('LENGTH(content) >= 1', name='check_content_not_empty'),
        CheckConstraint('category IN ("General", "Work", "Personal", "Ideas", "Tasks", "Other")', 
                       name='check_category_valid'),
    )
    
    @validates('title')
    def validate_title(self, key, title):
        """Validate title"""
        if not title or len(title.strip()) < 1:
            raise ValueError("Title cannot be empty")
        if len(title) > 200:
            raise ValueError("Title cannot exceed 200 characters")
        return title.strip()
    
    @validates('content')
    def validate_content(self, key, content):
        """Validate content"""
        if not content or len(content.strip()) < 1:
            raise ValueError("Content cannot be empty")
        return content.strip()
    
    @validates('category')
    def validate_category(self, key, category):
        """Validate category"""
        valid_categories = ["General", "Work", "Personal", "Ideas", "Tasks", "Other"]
        if category not in valid_categories:
            raise ValueError(f"Category must be one of: {', '.join(valid_categories)}")
        return category
    
    def to_dict(self):
        """Convert note to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'category': self.category,
            'is_archived': self.is_archived,
            'user_id': self.user_id,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<Note {self.title}>'