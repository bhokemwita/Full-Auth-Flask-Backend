"""
API Routes for Productivity App
"""
from flask import Blueprint, request, jsonify, session
from app import db
from app.models import User, Note
from app.schemas import UserSchema, LoginSchema, NoteSchema
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError
import logging

auth_bp = Blueprint('auth', __name__)
notes_bp = Blueprint('notes', __name__)
logger = logging.getLogger(__name__)

# Initialize schemas
user_schema = UserSchema()
login_schema = LoginSchema()
note_schema = NoteSchema()
notes_schema = NoteSchema(many=True)

# ============================================================================
# AUTHENTICATION ROUTES
# ============================================================================

@auth_bp.route('/signup', methods=['POST'])
def signup():
    """Register a new user"""
    try:
        data = request.json
        validated_data = user_schema.load(data)
        
        # Check if user exists
        if User.query.filter_by(username=validated_data['username']).first():
            return jsonify({'error': 'Username already exists'}), 409
        
        if User.query.filter_by(email=validated_data['email']).first():
            return jsonify({'error': 'Email already exists'}), 409
        
        # Create user
        user = User(
            username=validated_data['username'],
            email=validated_data['email']
        )
        user.set_password(validated_data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        # Log user in
        session['user_id'] = user.id
        session.permanent = True
        
        return jsonify(user_schema.dump(user)), 201
        
    except ValidationError as e:
        return jsonify({'errors': e.messages}), 400
    except IntegrityError:
        db.session.rollback()
        return jsonify({'error': 'Username or email already exists'}), 409
    except Exception as e:
        db.session.rollback()
        logger.error(f"Signup error: {str(e)}")
        return jsonify({'error': 'Failed to create account'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """Log in a user"""
    try:
        data = request.json
        validated_data = login_schema.load(data)
        
        user = User.query.filter_by(username=validated_data['username']).first()
        
        if not user or not user.check_password(validated_data['password']):
            return jsonify({'error': 'Invalid username or password'}), 401
        
        # Set session
        session['user_id'] = user.id
        session.permanent = True
        
        return jsonify(user_schema.dump(user)), 200
        
    except ValidationError as e:
        return jsonify({'errors': e.messages}), 400
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return jsonify({'error': 'Login failed'}), 500


@auth_bp.route('/logout', methods=['DELETE'])
def logout():
    """Log out a user"""
    session.clear()
    return jsonify({'message': 'Logged out successfully'}), 200


@auth_bp.route('/check_session', methods=['GET'])
def check_session():
    """Check if user is logged in"""
    if 'user_id' not in session:
        return jsonify({'error': 'Unauthorized'}), 401
    
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        return jsonify({'error': 'User not found'}), 401
    
    return jsonify(user_schema.dump(user)), 200


# ============================================================================
# NOTES ROUTES (Protected)
# ============================================================================

def get_current_user():
    """Helper to get current user from session"""
    if 'user_id' not in session:
        return None
    return User.query.get(session['user_id'])

@notes_bp.route('/notes', methods=['GET'])
def get_notes():
    """Get all notes for the current user with pagination"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    # Validate pagination
    if page < 1:
        page = 1
    if per_page < 1 or per_page > 50:
        per_page = 10
    
    # Query notes with pagination
    query = Note.query.filter_by(user_id=user.id).order_by(Note.created_at.desc())
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'notes': notes_schema.dump(paginated.items),
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': paginated.total,
            'pages': paginated.pages,
            'has_next': paginated.has_next,
            'has_prev': paginated.has_prev
        }
    }), 200


@notes_bp.route('/notes/<int:note_id>', methods=['GET'])
def get_note(note_id):
    """Get a single note"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    note = Note.query.get(note_id)
    if not note:
        return jsonify({'error': 'Note not found'}), 404
    
    # Check ownership
    if note.user_id != user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    return jsonify(note_schema.dump(note)), 200


@notes_bp.route('/notes', methods=['POST'])
def create_note():
    """Create a new note"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    try:
        data = request.json
        validated_data = note_schema.load(data)
        
        note = Note(
            title=validated_data['title'],
            content=validated_data['content'],
            category=validated_data.get('category', 'General'),
            is_archived=validated_data.get('is_archived', False),
            user_id=user.id
        )
        
        db.session.add(note)
        db.session.commit()
        
        return jsonify(note_schema.dump(note)), 201
        
    except ValidationError as e:
        return jsonify({'errors': e.messages}), 400
    except Exception as e:
        db.session.rollback()
        logger.error(f"Create note error: {str(e)}")
        return jsonify({'error': 'Failed to create note'}), 500


@notes_bp.route('/notes/<int:note_id>', methods=['PATCH'])
def update_note(note_id):
    """Update a note"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    note = Note.query.get(note_id)
    if not note:
        return jsonify({'error': 'Note not found'}), 404
    
    # Check ownership
    if note.user_id != user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    try:
        data = request.json
        
        # Partial update - only update provided fields
        if 'title' in data:
            note.title = data['title']
        if 'content' in data:
            note.content = data['content']
        if 'category' in data:
            note.category = data['category']
        if 'is_archived' in data:
            note.is_archived = data['is_archived']
        
        db.session.commit()
        
        return jsonify(note_schema.dump(note)), 200
        
    except ValidationError as e:
        return jsonify({'errors': e.messages}), 400
    except Exception as e:
        db.session.rollback()
        logger.error(f"Update note error: {str(e)}")
        return jsonify({'error': 'Failed to update note'}), 500


@notes_bp.route('/notes/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    """Delete a note"""
    user = get_current_user()
    if not user:
        return jsonify({'error': 'Unauthorized'}), 401
    
    note = Note.query.get(note_id)
    if not note:
        return jsonify({'error': 'Note not found'}), 404
    
    # Check ownership
    if note.user_id != user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    db.session.delete(note)
    db.session.commit()
    
    return jsonify({'message': 'Note deleted successfully'}), 200