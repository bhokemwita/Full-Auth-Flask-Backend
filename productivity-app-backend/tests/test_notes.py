"""
Unit tests for notes routes
"""
import unittest
import json
from app import create_app, db
from app.models import User, Note

class TestNotes(unittest.TestCase):
    """Test cases for notes CRUD operations"""
    
    def setUp(self):
        """Set up test client and database"""
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
            
            # Create test user
            user = User(username='testuser', email='test@example.com')
            user.set_password('Password123')
            db.session.add(user)
            db.session.commit()
            
            # Login to get session
            self.client.post('/api/login',
                json={
                    'username': 'testuser',
                    'password': 'Password123'
                }
            )
    
    def tearDown(self):
        """Clean up after tests"""
        with self.app.app_context():
            db.drop_all()
    
    # ----- Create Notes -----
    def test_create_note_success(self):
        """Test successful note creation"""
        response = self.client.post('/api/notes',
            json={
                'title': 'Test Note',
                'content': 'This is a test note.',
                'category': 'Personal'
            }
        )
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['title'], 'Test Note')
        self.assertEqual(data['content'], 'This is a test note.')
        self.assertEqual(data['category'], 'Personal')
        self.assertIn('id', data)
    
    def test_create_note_missing_title(self):
        """Test creating note without title"""
        response = self.client.post('/api/notes',
            json={
                'content': 'This is a test note.'
            }
        )
        self.assertEqual(response.status_code, 400)
    
    def test_create_note_missing_content(self):
        """Test creating note without content"""
        response = self.client.post('/api/notes',
            json={
                'title': 'Test Note'
            }
        )
        self.assertEqual(response.status_code, 400)
    
    def test_create_note_empty_title(self):
        """Test creating note with empty title"""
        response = self.client.post('/api/notes',
            json={
                'title': '',
                'content': 'This is a test note.'
            }
        )
        self.assertEqual(response.status_code, 400)
    
    def test_create_note_empty_content(self):
        """Test creating note with empty content"""
        response = self.client.post('/api/notes',
            json={
                'title': 'Test Note',
                'content': ''
            }
        )
        self.assertEqual(response.status_code, 400)
    
    def test_create_note_invalid_category(self):
        """Test creating note with invalid category"""
        response = self.client.post('/api/notes',
            json={
                'title': 'Test Note',
                'content': 'This is a test note.',
                'category': 'Invalid'
            }
        )
        self.assertEqual(response.status_code, 400)
    
    # ----- Get Notes -----
    def test_get_notes_success(self):
        """Test getting all notes"""
        # Create a note first
        self.client.post('/api/notes',
            json={
                'title': 'Test Note',
                'content': 'This is a test note.'
            }
        )
        
        response = self.client.get('/api/notes')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertIn('notes', data)
        self.assertIn('pagination', data)
        self.assertEqual(len(data['notes']), 1)
    
    def test_get_notes_pagination(self):
        """Test pagination on notes index"""
        # Create multiple notes
        for i in range(15):
            self.client.post('/api/notes',
                json={
                    'title': f'Note {i+1}',
                    'content': f'Content {i+1}'
                }
            )
        
        # Test page 1 with 5 per page
        response = self.client.get('/api/notes?page=1&per_page=5')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(len(data['notes']), 5)
        self.assertEqual(data['pagination']['page'], 1)
        self.assertEqual(data['pagination']['per_page'], 5)
        self.assertEqual(data['pagination']['total'], 15)
        self.assertEqual(data['pagination']['pages'], 3)
        self.assertTrue(data['pagination']['has_next'])
        self.assertFalse(data['pagination']['has_prev'])
        
        # Test page 3
        response = self.client.get('/api/notes?page=3&per_page=5')
        data = json.loads(response.data)
        self.assertEqual(len(data['notes']), 5)
        self.assertEqual(data['pagination']['page'], 3)
        self.assertFalse(data['pagination']['has_next'])
        self.assertTrue(data['pagination']['has_prev'])
    
    def test_get_note_success(self):
        """Test getting a single note"""
        # Create a note
        create_response = self.client.post('/api/notes',
            json={
                'title': 'Test Note',
                'content': 'This is a test note.'
            }
        )
        note_id = json.loads(create_response.data)['id']
        
        # Get the note
        response = self.client.get(f'/api/notes/{note_id}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['title'], 'Test Note')
        self.assertEqual(data['content'], 'This is a test note.')
    
    def test_get_nonexistent_note(self):
        """Test getting a note that doesn't exist"""
        response = self.client.get('/api/notes/999')
        self.assertEqual(response.status_code, 404)
    
    # ----- Update Notes -----
    def test_update_note_success(self):
        """Test successful note update"""
        # Create a note
        create_response = self.client.post('/api/notes',
            json={
                'title': 'Original Title',
                'content': 'Original content.'
            }
        )
        note_id = json.loads(create_response.data)['id']
        
        # Update the note
        response = self.client.patch(f'/api/notes/{note_id}',
            json={
                'title': 'Updated Title',
                'content': 'Updated content.',
                'category': 'Work'
            }
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['title'], 'Updated Title')
        self.assertEqual(data['content'], 'Updated content.')
        self.assertEqual(data['category'], 'Work')
    
    def test_update_note_partial(self):
        """Test partial note update (only title)"""
        # Create a note
        create_response = self.client.post('/api/notes',
            json={
                'title': 'Original Title',
                'content': 'Original content.',
                'category': 'Personal'
            }
        )
        note_id = json.loads(create_response.data)['id']
        
        # Update only the title
        response = self.client.patch(f'/api/notes/{note_id}',
            json={
                'title': 'Updated Title'
            }
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['title'], 'Updated Title')
        self.assertEqual(data['content'], 'Original content.')
        self.assertEqual(data['category'], 'Personal')
    
    def test_update_note_archive(self):
        """Test archiving a note"""
        # Create a note
        create_response = self.client.post('/api/notes',
            json={
                'title': 'Test Note',
                'content': 'Test content.'
            }
        )
        note_id = json.loads(create_response.data)['id']
        
        # Archive the note
        response = self.client.patch(f'/api/notes/{note_id}',
            json={
                'is_archived': True
            }
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data['is_archived'])
    
    # ----- Delete Notes -----
    def test_delete_note_success(self):
        """Test successful note deletion"""
        # Create a note
        create_response = self.client.post('/api/notes',
            json={
                'title': 'Test Note',
                'content': 'Test content.'
            }
        )
        note_id = json.loads(create_response.data)['id']
        
        # Delete the note
        response = self.client.delete(f'/api/notes/{note_id}')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Note deleted successfully')
        
        # Verify note is deleted
        get_response = self.client.get(f'/api/notes/{note_id}')
        self.assertEqual(get_response.status_code, 404)
    
    def test_delete_nonexistent_note(self):
        """Test deleting a note that doesn't exist"""
        response = self.client.delete('/api/notes/999')
        self.assertEqual(response.status_code, 404)
    
    # ----- Authorization Tests -----
    def test_create_note_unauthenticated(self):
        """Test creating note without authentication"""
        # Logout first
        self.client.delete('/api/logout')
        
        response = self.client.post('/api/notes',
            json={
                'title': 'Test Note',
                'content': 'This is a test note.'
            }
        )
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['error'], 'Unauthorized')
    
    def test_get_notes_unauthenticated(self):
        """Test getting notes without authentication"""
        # Logout first
        self.client.delete('/api/logout')
        
        response = self.client.get('/api/notes')
        self.assertEqual(response.status_code, 401)
    
    def test_update_note_unauthenticated(self):
        """Test updating note without authentication"""
        # Logout first
        self.client.delete('/api/logout')
        
        response = self.client.patch('/api/notes/1',
            json={
                'title': 'Updated Title'
            }
        )
        self.assertEqual(response.status_code, 401)
    
    def test_delete_note_unauthenticated(self):
        """Test deleting note without authentication"""
        # Logout first
        self.client.delete('/api/logout')
        
        response = self.client.delete('/api/notes/1')
        self.assertEqual(response.status_code, 401)

if __name__ == '__main__':
    unittest.main()