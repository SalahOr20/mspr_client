from django.urls import path
from ptk_client.views.register_view import register_client
from ptk_client.views.login_view import login_client
from ptk_client.views.client_view import get_client_by_id

urlpatterns = [
    # Authentification
    path('register/', register_client, name='register-client'),
    path('login/', login_client, name='login-client'),
    # Clients
    path('clients/<str:client_id>/', get_client_by_id, name='get-client-by-id'),
]
