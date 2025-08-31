from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from ptk_client.models import Client
from ptk_client.serializers import ClientSerializer

@api_view(['GET'])
@permission_classes([])  # Pas d'authentification requise
def get_client_by_id(request, client_id):
    """Récupère un client par son UUID"""
    try:
        client = Client.objects.get(id=client_id)
        serializer = ClientSerializer(client)
        return Response(serializer.data, status=status.HTTP_200_OK)
    except Client.DoesNotExist:
        return Response({
            'message': f'Client {client_id} non trouvé'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({
            'message': f'Erreur lors de la récupération du client: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
