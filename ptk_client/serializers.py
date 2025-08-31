from rest_framework import serializers
from ptk_client.models import Client

class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ['id', 'email', 'nom', 'prenom', 'telephone', 'created_at']
        read_only_fields = ['id', 'created_at']
