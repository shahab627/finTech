from django.test import TestCase

# Create your tests here.
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from decimal import Decimal
from .models import Transaction

User = get_user_model()


class TransactionCreateTestCase(TestCase):
    """Test cases for transaction creation"""
    
    def setUp(self):
        self.client = APIClient()
        self.transactions_url = reverse('transactions')
        
        # Create and authenticate user
        self.user = User.objects.create_user(
            email='transactiontest@example.com',
            password='TestPass123!'
        )
        
        # Get JWT token
        login_url = reverse('user-login')
        response = self.client.post(login_url, {
            'email': 'transactiontest@example.com',
            'password': 'TestPass123!'
        }, format='json')
        
        self.access_token = response.data['data']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
    
    def test_create_transaction_success(self):
        """Test successful transaction creation"""
        transaction_data = {
            'amount': '150.50',
            'type': 'credit',
            'description': 'Test transaction'
        }
        
        response = self.client.post(self.transactions_url, transaction_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['success'], True)
        self.assertEqual(response.data['data']['amount'], transaction_data['amount'])
        self.assertEqual(response.data['data']['type'], transaction_data['type'])
        
        # Verify in database
        self.assertTrue(Transaction.objects.filter(user=self.user).exists())
    
    def test_create_transaction_negative_amount(self):
        """Test transaction creation with negative amount"""
        transaction_data = {
            'amount': '-50.00',
            'type': 'credit',
            'description': 'Invalid transaction'
        }
        
        response = self.client.post(self.transactions_url, transaction_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['success'], False)
    
    def test_create_transaction_invalid_type(self):
        """Test transaction creation with invalid type"""
        transaction_data = {
            'amount': '100.00',
            'type': 'invalid_type',
            'description': 'Invalid type'
        }
        
        response = self.client.post(self.transactions_url, transaction_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data['success'], False)
    
    def test_create_transaction_unauthenticated(self):
        """Test transaction creation without authentication"""
        self.client.credentials()  # Remove authentication
        
        transaction_data = {
            'amount': '100.00',
            'type': 'credit',
            'description': 'Test'
        }
        
        response = self.client.post(self.transactions_url, transaction_data, format='json')
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class TransactionListTestCase(TestCase):
    """Test cases for listing transactions"""
    
    def setUp(self):
        self.client = APIClient()
        self.transactions_url = reverse('transactions')
        
        # Create and authenticate user
        self.user = User.objects.create_user(
            email='listtest@example.com',
            password='TestPass123!'
        )
        
        # Get JWT token
        login_url = reverse('user-login')
        response = self.client.post(login_url, {
            'email': 'listtest@example.com',
            'password': 'TestPass123!'
        }, format='json')
        
        self.access_token = response.data['data']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        
        # Create sample transactions
        Transaction.objects.create(
            user=self.user,
            amount=Decimal('100.00'),
            type='credit',
            description='Credit 1'
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal('50.00'),
            type='debit',
            description='Debit 1'
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal('200.00'),
            type='credit',
            description='Credit 2'
        )
    
    def test_list_transactions_success(self):
        """Test successful listing of transactions"""
        response = self.client.get(self.transactions_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['success'], True)
        self.assertIn('data', response.data)
        self.assertIn('transactions', response.data['data'])
        self.assertEqual(len(response.data['data']['transactions']), 3)
    
    def test_list_transactions_filter_by_type(self):
        """Test filtering transactions by type"""
        response = self.client.get(f"{self.transactions_url}?type=credit")
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        transactions = response.data['data']['transactions']
        self.assertEqual(len(transactions), 2)
        
        for transaction in transactions:
            self.assertEqual(transaction['type'], 'credit')
    
    def test_list_transactions_filter_by_amount(self):
        """Test filtering transactions by amount range"""
        response = self.client.get(f"{self.transactions_url}?min_amount=100&max_amount=200")
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        transactions = response.data['data']['transactions']
        
        for transaction in transactions:
            amount = Decimal(transaction['amount'])
            self.assertTrue(Decimal('100') <= amount <= Decimal('200'))
    
    def test_list_transactions_pagination(self):
        """Test transaction pagination"""
        response = self.client.get(f"{self.transactions_url}?limit=2&offset=0")
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['data']['transactions']), 2)
        self.assertIn('pagination', response.data['data'])
        self.assertEqual(response.data['data']['pagination']['limit'], 2)
    
    def test_list_transactions_unauthenticated(self):
        """Test listing transactions without authentication"""
        self.client.credentials()  # Remove authentication
        response = self.client.get(self.transactions_url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class TransactionSummaryTestCase(TestCase):
    """Test cases for transaction summary"""
    
    def setUp(self):
        self.client = APIClient()
        self.summary_url = reverse('transaction-summary')
        
        # Create and authenticate user
        self.user = User.objects.create_user(
            email='summarytest@example.com',
            password='TestPass123!'
        )
        
        # Get JWT token
        login_url = reverse('user-login')
        response = self.client.post(login_url, {
            'email': 'summarytest@example.com',
            'password': 'TestPass123!'
        }, format='json')
        
        self.access_token = response.data['data']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        
        # Create sample transactions
        Transaction.objects.create(
            user=self.user,
            amount=Decimal('1000.00'),
            type='credit',
            description='Salary'
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal('500.00'),
            type='credit',
            description='Bonus'
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal('300.00'),
            type='debit',
            description='Rent'
        )
        Transaction.objects.create(
            user=self.user,
            amount=Decimal('200.00'),
            type='debit',
            description='Utilities'
        )
    
    def test_transaction_summary_success(self):
        """Test successful transaction summary retrieval"""
        response = self.client.get(self.summary_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['success'], True)
        
        summary = response.data['data']
        self.assertEqual(Decimal(summary['total_credits']), Decimal('1500.00'))
        self.assertEqual(Decimal(summary['total_debits']), Decimal('500.00'))
        self.assertEqual(Decimal(summary['current_balance']), Decimal('1000.00'))
        self.assertEqual(summary['transaction_count'], 4)
    
    def test_transaction_summary_no_transactions(self):
        """Test summary with no transactions"""
        # Create new user with no transactions
        new_user = User.objects.create_user(
            email='notrxtest@example.com',
            password='TestPass123!'
        )
        
        # Login as new user
        login_response = self.client.post(reverse('user-login'), {
            'email': 'notrxtest@example.com',
            'password': 'TestPass123!'
        }, format='json')
        
        new_token = login_response.data['data']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {new_token}')
        
        response = self.client.get(self.summary_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        summary = response.data['data']
        self.assertEqual(Decimal(summary['total_credits']), Decimal('0.00'))
        self.assertEqual(Decimal(summary['total_debits']), Decimal('0.00'))
        self.assertEqual(Decimal(summary['current_balance']), Decimal('0.00'))
        self.assertEqual(summary['transaction_count'], 0)


class TransactionDeleteTestCase(TestCase):
    """Test cases for transaction deletion"""
    
    def setUp(self):
        self.client = APIClient()
        
        # Create and authenticate user
        self.user = User.objects.create_user(
            email='deletetest@example.com',
            password='TestPass123!'
        )
        
        # Get JWT token
        login_url = reverse('user-login')
        response = self.client.post(login_url, {
            'email': 'deletetest@example.com',
            'password': 'TestPass123!'
        }, format='json')
        
        self.access_token = response.data['data']['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.access_token}')
        
        # Create a transaction to delete
        self.transaction = Transaction.objects.create(
            user=self.user,
            amount=Decimal('100.00'),
            type='credit',
            description='To be deleted'
        )
    
    def test_delete_transaction_success(self):
        """Test successful transaction deletion"""
        delete_url = reverse('transaction-detail', kwargs={'transaction_id': self.transaction.id})
        response = self.client.delete(delete_url)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['success'], True)
        
        # Verify deletion
        self.assertFalse(Transaction.objects.filter(id=self.transaction.id).exists())
    
    def test_delete_nonexistent_transaction(self):
        """Test deleting non-existent transaction"""
        delete_url = reverse('transaction-detail', kwargs={'transaction_id': 99999})
        response = self.client.delete(delete_url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data['success'], False)
    
    def test_delete_other_user_transaction(self):
        """Test deleting another user's transaction"""
        # Create another user
        other_user = User.objects.create_user(
            email='otheruser@example.com',
            password='TestPass123!'
        )
        
        # Create transaction for other user
        other_transaction = Transaction.objects.create(
            user=other_user,
            amount=Decimal('200.00'),
            type='credit',
            description='Other user transaction'
        )
        
        # Try to delete other user's transaction
        delete_url = reverse('transaction-detail', kwargs={'transaction_id': other_transaction.id})
        response = self.client.delete(delete_url)
        
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        
        # Verify transaction still exists
        self.assertTrue(Transaction.objects.filter(id=other_transaction.id).exists())