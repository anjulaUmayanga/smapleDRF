import hashlib
import os
from django.db import models
from django.utils import timezone


class Document(models.Model):
    file_name = models.CharField(max_length=255)
    file_hash = models.CharField(max_length=255, unique=True)
    uploaded_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return self.file_name
    
    @staticmethod
    def generate_file_hash(file):
        """Generate a hash for the uploaded file"""
        file_content = file.read()
        file.seek(0)  # Reset file pointer
        return hashlib.md5(file_content).hexdigest() + '.' + file.name.split('.')[-1]
