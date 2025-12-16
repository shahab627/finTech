from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model

User = get_user_model()


class UserRegistrationTestCase(TestCase):
    """Test cases for user registration"""
    
    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse('user-register')
        self.valid_user_data = {
            'email': 'testuser@example.com',
            'password': 'TestPass123!',
            'password_confirm': 'TestPass123!',
            'first_name': 'Test',
            'last_name': 'User'
        }
    
    def test_user_registration_success(self):
        """Test successful user registration"""
        response = self.client.post(self.register_url, self.valid_user_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['success'], True)
        self.assertIn('data', response.data)
        self.assertEqual(response.data['data']['email'], self.valid_user_data['email'])
        
        # Verify user was created in database
        self.assertTrue(User.objects.filter(email=self.valid_user_data['email']).exists())
    
    def test_user_registration_password_mismatch(self):
        """Test registration with mismatched passwords"""
        invalid_data = self.valid_user_data.copy()
        invalid_data['password_confirm'] = 'DifferentPass123!'
        
        response = self.client.post(self.register_url, invalid_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['success'], False)
    
    def test_user_registration_duplicate_email(self):
        """Test registration with existing email"""
        # Create first user
        self.client.post(self.register_url, self.valid_user_data, format='json')
        
        # Try to create another user with same email
        response = self.client.post(self.register_url, self.valid_user_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['success'], False)
    
    def test_user_registration_missing_fields(self):
        """Test registration with missing required fields"""
        invalid_data = {
            'email': 'test@example.com'
            # Missing password fields
        }
        
        response = self.client.post(self.register_url, invalid_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['success'], False)


class UserLoginTestCase(TestCase):
    """Test cases for user login"""
    
    def setUp(self):
        self.client = APIClient()
        self.login_url = reverse('user-login')
        self.user_data = {
            'email': 'logintest@example.com',
            'password': 'TestPass123!'
        }
        
        # Create a user for login tests
        self.user = User.objects.create_user(
            email=self.user_data['email'],
            password=self.user_data['password']
        )
    
    def test_user_login_success(self):
        """Test successful user login"""
        response = self.client.post(self.login_url, self.user_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['success'], True)
        self.assertIn('data', response.data)
        self.assertIn('access', response.data['data'])
        self.assertIn('refresh', response.data['data'])
        self.assertIn('user', response.data['data'])
    
    def test_user_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        invalid_data = {
            'email': self.user_data['email'],
            'password': 'WrongPassword123!'
        }
        
        response = self.client.post(self.login_url, invalid_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data['success'], False)
    
    def test_user_login_nonexistent_user(self):
        """Test login with non-existent user"""
        invalid_data = {
            'email': 'nonexistent@example.com',
            'password': 'TestPass123!'
        }
        
        response = self.client.post(self.login_url, invalid_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data['success'], False)
    
    def test_user_login_missing_fields(self):
        """Test login with missing fields"""
        invalid_data = {'email': self.user_data['email']}
        
        response = self.client.post(self.login_url, invalid_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['success'], False)


class UserProfileTestCase(TestCase):
    """Test cases for user profile"""
    
    def setUp(self):
        self.client = APIClient()
        self.profile_url = reverse('user-profile')
        
        # Create a user and authenticate
        self.user = User.objects.create_user(
            email='profiletest@example.com',
            password='TestPass123!',
            first_name='Profile',
            last_name='Test'
        )
        
        # Get JWT token
        login_url = reverse('user-login')
        response = self.client.post(login_url, {
            'email': 'profiletest@example.com',
            'password': 'TestPass123!'
        }, format='json')
        
        self.access_token = response.data['data']['access']
    
    def test_get_profile_authenticated(self):
        """Test getting profile with valid authentication"""
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        response = self.client.get(self.profile_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['success'], True)
        self.assertEqual(response.data['data']['email'], self.user.email)
        self.assertEqual(response.data['data']['first_name'], self.user.first_name)
    
    def test_get_profile_unauthenticated(self):
        """Test getting profile without authentication"""
        response = self.client.get(self.profile_url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)