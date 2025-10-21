from rest_framework import serializers
from .models import Document


class DocumentUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['file_name', 'file_hash']


class DocumentUploadResponseSerializer(serializers.Serializer):
    data = DocumentUploadSerializer()
    message = serializers.CharField()
    status = serializers.CharField()
    code = serializers.IntegerField()
