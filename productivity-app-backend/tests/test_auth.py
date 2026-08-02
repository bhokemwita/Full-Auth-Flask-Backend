"""
Unit tests for authentication routes
"""
import unittest
import json
from app import create_app, db
from app.models import User

class TestAuth(unittest.TestCase):
    """Test cases for authentication"""
    
    def setUp(self):
        """Set up test client and database"""
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['WTF_CSRF_ENABLED'] = False
        self.client = self.app.test_client()
        
        with self.app.app_context():
            db.create_all()
    
    def tearDown(self):
        """Clean up after tests"""
        with self.app.app_context():
            db.drop_all()
    
    # ----- Signup Tests -----
    def test_signup_success(self):
        """Test successful user registration"""
        response = self.client.post('/api/signup',
            json={
                'username': 'testuser',
                'email': 'test@example.com',
                'password': 'Password123'
            }
        )
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertEqual(data['username'], 'testuser')
        self.assertEqual(data['email'], 'test@example.com')
        self.assertNotIn('password', data)
    
    def test_signup_duplicate_username(self):
        """Test signup with duplicate username"""
        # First signup
        self.client.post('/api/signup',
            json={
                'username': 'testuser',
                'email': 'test1@example.com',
                'password': 'Password123'
            }
        )
        
        # Second signup with same username
        response = self.client.post('/api/signup',
            json={
                'username': 'testuser',
                'email': 'test2@example.com',
                'password': 'Password123'
            }
        )
        self.assertEqual(response.status_code, 409)
        data = json.loads(response.data)
        self.assertEqual(data['error'], 'Username already exists')
    
    def test_signup_duplicate_email(self):
        """Test signup with duplicate email"""
        # First signup
        self.client.post('/api/signup',
            json={
                'username': 'testuser1',
                'email': 'test@example.com',
                'password': 'Password123'
            }
        )
        
        # Second signup with same email
        response = self.client.post('/api/signup',
            json={
                'username': 'testuser2',
                'email': 'test@example.com',
                'password': 'Password123'
            }
        )
        self.assertEqual(response.status_code, 409)
        data = json.loads(response.data)
        self.assertEqual(data['error'], 'Email already exists')
    
    def test_signup_short_username(self):
        """Test signup with username too short"""
        response = self.client.post('/api/signup',
            json={
                'username': 'ab',  # Too short
                'email': 'test@example.com',
                'password': 'Password123'
            }
        )
        self.assertEqual(response.status_code, 400)
    
    def test_signup_weak_password(self):
        """Test signup with weak password"""
        response = self.client.post('/api/signup',
            json={
                'username': 'testuser',
                'email': 'test@example.com',
                'password': 'weak'  # Too weak
            }
        )
        self.assertEqual(response.status_code, 400)
    
    # ----- Login Tests -----
    def test_login_success(self):
        """Test successful login"""
        # First signup
        self.client.post('/api/signup',
            json={
                'username': 'testuser',
                'email': 'test@example.com',
                'password': 'Password123'
            }
        )
        
        # Then login
        response = self.client.post('/api/login',
            json={
                'username': 'testuser',
                'password': 'Password123'
            }
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['username'], 'testuser')
    
    def test_login_invalid_username(self):
        """Test login with invalid username"""
        response = self.client.post('/api/login',
            json={
                'username': 'nonexistent',
                'password': 'Password123'
            }
        )
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['error'], 'Invalid username or password')
    
    def test_login_invalid_password(self):
        """Test login with invalid password"""
        # First signup
        self.client.post('/api/signup',
            json={
                'username': 'testuser',
                'email': 'test@example.com',
                'password': 'Password123'
            }
        )
        
        # Then login with wrong password
        response = self.client.post('/api/login',
            json={
                'username': 'testuser',
                'password': 'WrongPassword'
            }
        )
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['error'], 'Invalid username or password')
    
    # ----- Session Tests -----
    def test_check_session_logged_in(self):
        """Test checking session when logged in"""
        # Signup and login
        self.client.post('/api/signup',
            json={
                'username': 'testuser',
                'email': 'test@example.com',
                'password': 'Password123'
            }
        )
        self.client.post('/api/login',
            json={
                'username': 'testuser',
                'password': 'Password123'
            }
        )
        
        # Check session
        response = self.client.get('/api/check_session')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['username'], 'testuser')
    
    def test_check_session_logged_out(self):
        """Test checking session when logged out"""
        response = self.client.get('/api/check_session')
        self.assertEqual(response.status_code, 401)
        data = json.loads(response.data)
        self.assertEqual(data['error'], 'Unauthorized')
    
    def test_logout(self):
        """Test logout"""
        # Signup and login
        self.client.post('/api/signup',
            json={
                'username': 'testuser',
                'email': 'test@example.com',
                'password': 'Password123'
            }
        )
        self.client.post('/api/login',
            json={
                'username': 'testuser',
                'password': 'Password123'
            }
        )
        
        # Logout
        response = self.client.delete('/api/logout')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['message'], 'Logged out successfully')
        
        # Verify session is cleared
        session_check = self.client.get('/api/check_session')
        self.assertEqual(session_check.status_code, 401)

if __name__ == '__main__':
    unittest.main()