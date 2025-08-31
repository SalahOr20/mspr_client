from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
import json
from ptk_client.services.registration_service import register_client_service
from ptk_client.rabbitmq import publish_client_created

@api_view(['POST'])
@permission_classes([AllowAny])
def register_client(request):
    print(f"🔍 Content-Type: {request.content_type}")
    print(f"🔍 Request data: {request.data}")
    
    # Utiliser directement request.data (Django REST Framework l'a déjà parsé)
    data = request.data
    print(f"🔍 Données finales: {data}")
    
    response = register_client_service(data)
    
    # Si l'enregistrement est réussi, publier l'événement
    if response.status_code == 201:
        try:
            # Les données du client sont déjà publiées dans le service
            print("✅ Événement client.created déjà publié par le service")
        except Exception as e:
            print(f"❌ Erreur lors de la publication de l'événement client.created: {e}")
    
    return response
