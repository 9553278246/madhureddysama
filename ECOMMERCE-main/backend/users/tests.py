from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from rest_framework.authtoken.models import Token
from .models import UserProfile, SellerProfile

class UserRegistrationTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.register_url = reverse('user-register')
        self.user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'testpassword123',
            'confirm_password': 'testpassword123',
            'first_name': 'Test',
            'last_name': 'User',
            'user_type': 'customer'
        }
    
    def test_user_registration(self):
        response = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue('token' in response.data)
        self.assertTrue('user' in response.data)
        self.assertTrue('profile' in response.data)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(UserProfile.objects.count(), 1)

class UserAuthenticationTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        self.token_url = reverse('auth-token')
    
    def test_user_authentication(self):
        response = self.client.post(self.token_url, {
            'username': 'testuser',
            'password': 'testpassword123'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue('token' in response.data)
        self.assertTrue('user' in response.data)
        self.assertTrue('profile' in response.data)

class UserProfileTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        self.profile_url = reverse('user-profile')
    
    def test_get_profile(self):
        response = self.client.get(self.profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['user']['username'], 'testuser')
    
    def test_update_profile(self):
        data = {
            'phone_number': '1234567890',
            'address': 'Test Address'
        }
        response = self.client.patch(self.profile_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['phone_number'], '1234567890')
        self.assertEqual(response.data['address'], 'Test Address')

class SellerProfileTest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpassword123'
        )
        self.token = Token.objects.create(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION='Token ' + self.token.key)
        self.seller_register_url = reverse('seller-register')
        self.seller_profile_url = reverse('seller-profile')
        self.seller_data = {
            'shop_name': 'Test Shop',
            'shop_address': 'Test Shop Address',
            'shop_latitude': 12.9716,
            'shop_longitude': 77.5946,
            'shop_description': 'Test Shop Description',
            'email': 'shop@example.com',
            'phone_number': '1234567890'
        }
    
    def test_seller_registration(self):
        response = self.client.post(self.seller_register_url, self.seller_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['shop_name'], 'Test Shop')
        self.assertEqual(SellerProfile.objects.count(), 1)
    
    def test_get_seller_profile(self):
        # First register as a seller
        self.client.post(self.seller_register_url, self.seller_data, format='json')
        
        # Then get the profile
        response = self.client.get(self.seller_profile_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['shop_name'], 'Test Shop')
    
    def test_update_seller_profile(self):
        # First register as a seller
        self.client.post(self.seller_register_url, self.seller_data, format='json')
        
        # Then update the profile
        data = {
            'shop_description': 'Updated Shop Description',
            'phone_number': '0987654321'
        }
        response = self.client.patch(self.seller_profile_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['shop_description'], 'Updated Shop Description')
        self.assertEqual(response.data['phone_number'], '0987654321')
