from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os

from .models import Document
from .serializers import DocumentUploadResponseSerializer


class DocumentUploadView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    
    def post(self, request, *args, **kwargs):
        try:
            # Check if file is provided in the request
            if 'file' not in request.FILES:
                return Response({
                    "message": "No file provided",
                    "status": "error",
                    "code": 400
                }, status=status.HTTP_400_BAD_REQUEST)
            
            uploaded_file = request.FILES['file']
            
            # Generate file hash
            file_hash = Document.generate_file_hash(uploaded_file)
            
            # Check if file with same hash already exists
            if Document.objects.filter(file_hash=file_hash).exists():
                existing_document = Document.objects.get(file_hash=file_hash)
                return Response({
                    "data": {
                        "file_name": existing_document.file_name,
                        "file_hash": existing_document.file_hash
                    },
                    "message": "Document already exists",
                    "status": "success",
                    "code": 200
                }, status=status.HTTP_200_OK)
            
            # Save file to storage
            file_path = default_storage.save(f'documents/{file_hash}', uploaded_file)
            
            # Create document record
            document = Document.objects.create(
                file_name=uploaded_file.name,
                file_hash=file_hash
            )
            
            # Prepare response data
            response_data = {
                "data": {
                    "file_name": document.file_name,
                    "file_hash": document.file_hash
                },
                "message": "Document Uploaded successfully",
                "status": "success",
                "code": 200
            }
            
            return Response(response_data, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response({
                "message": f"Error uploading document: {str(e)}",
                "status": "error",
                "code": 500
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
