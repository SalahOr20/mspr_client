from django.test import TestCase
from rest_framework.test import APITestCase
from rest_framework import status
from unittest.mock import patch, MagicMock
from ptk_client.services.registration_service import register_client_service
from ptk_client.services.login_service import login_client_service
from ptk_client.models import Client

class RegistrationServiceTest(TestCase):
    def setUp(self):
        self.valid_data = {
            'email': 'test@example.com',
            'password': 'testpass123',
            'nom': 'Doe',
            'prenom': 'John',
            'telephone': '0123456789'
        }

    @patch('ptk_client.services.registration_service.publish_client_created')
    def test_register_client_success(self, mock_publish):
        """Test d'inscription réussie d'un client"""
        mock_publish.return_value = None
        
        response = register_client_service(self.valid_data)
        
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn('message', response.data)
        self.assertIn('refresh', response.data)
        self.assertIn('access', response.data)
        self.assertIn('email', response.data)
        self.assertEqual(response.data['email'], self.valid_data['email'])
        
        # Vérifier que le client a été créé en base
        client = Client.objects.get(email=self.valid_data['email'])
        self.assertEqual(client.nom, self.valid_data['nom'])
        self.assertEqual(client.prenom, self.valid_data['prenom'])
        
        # Vérifier que RabbitMQ a été appelé
        mock_publish.assert_called_once()

    def test_register_client_invalid_data(self):
        """Test d'inscription avec des données invalides"""
        invalid_data = {
            'email': 'invalid-email',
            'password': 'testpass123',
            'nom': 'Doe',
            'prenom': 'John'
        }
        
        response = register_client_service(invalid_data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('errors', response.data)

    def test_register_client_missing_required_fields(self):
        """Test d'inscription avec des champs manquants"""
        incomplete_data = {
            'email': 'test@example.com',
            'password': 'testpass123'
            # nom et prenom manquants
        }
        
        response = register_client_service(incomplete_data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('errors', response.data)

    @patch('ptk_client.services.registration_service.publish_client_created')
    def test_register_client_duplicate_email(self, mock_publish):
        """Test d'inscription avec un email déjà existant"""
        # Créer un client existant
        Client.objects.create_user(**self.valid_data)
        
        response = register_client_service(self.valid_data)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('errors', response.data)
        self.assertIn('email', response.data['errors'])

    @patch('ptk_client.services.registration_service.publish_client_created')
    def test_register_client_rabbitmq_error(self, mock_publish):
        """Test d'inscription avec une erreur RabbitMQ"""
        mock_publish.side_effect = Exception("RabbitMQ error")
        
        response = register_client_service(self.valid_data)
        
        # Le service devrait retourner une erreur 500 si RabbitMQ échoue
        self.assertEqual(response.status_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
        self.assertIn('message', response.data)
        self.assertIn('Erreur inattendue', response.data['message'])

class LoginServiceTest(TestCase):
    def setUp(self):
        self.client_data = {
            'email': 'test@example.com',
            'password': 'testpass123',
            'nom': 'Doe',
            'prenom': 'John'
        }
        self.client = Client.objects.create_user(**self.client_data)
        self.login_data = {
            'email': 'test@example.com',
            'password': 'testpass123'
        }

    def test_login_success(self):
        """Test de connexion réussie"""
        response = login_client_service(self.login_data)
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('message', response.data)
        self.assertIn('refresh', response.data)
        self.assertIn('access', response.data)
        self.assertIn('user', response.data)
        self.assertEqual(response.data['user']['email'], self.login_data['email'])

    def test_login_missing_credentials(self):
        """Test de connexion sans identifiants"""
        response = login_client_service({})
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('message', response.data)
        self.assertIn('requis', response.data['message'])

    def test_login_invalid_credentials(self):
        """Test de connexion avec des identifiants incorrects"""
        invalid_data = {
            'email': 'test@example.com',
            'password': 'wrongpassword'
        }
        
        response = login_client_service(invalid_data)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('message', response.data)
        self.assertIn('incorrects', response.data['message'])

    def test_login_inactive_user(self):
        """Test de connexion avec un utilisateur inactif"""
        self.client.is_active = False
        self.client.save()
        
        response = login_client_service(self.login_data)
        
        # Django authenticate retourne None pour un utilisateur inactif
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('message', response.data)
        self.assertIn('incorrects', response.data['message'])

    def test_login_nonexistent_user(self):
        """Test de connexion avec un utilisateur inexistant"""
        nonexistent_data = {
            'email': 'nonexistent@example.com',
            'password': 'testpass123'
        }
        
        response = login_client_service(nonexistent_data)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn('message', response.data)
        self.assertIn('incorrects', response.data['message'])

    def test_login_missing_email(self):
        """Test de connexion sans email pour user"""
        data_without_email = {
            'password': 'testpass123'
        }
        
        response = login_client_service(data_without_email)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('message', response.data)
        self.assertIn('requis', response.data['message'])

    def test_login_missing_password(self):
        """Test de connexion sans mot de passe"""
        data_without_password = {
            'email': 'test@example.com'
        }
        
        response = login_client_service(data_without_password)
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('message', response.data)
        self.assertIn('requis', response.data['message'])
