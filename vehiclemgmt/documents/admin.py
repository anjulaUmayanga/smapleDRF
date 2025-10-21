from django.contrib import admin
from .models import Document

# Register your models here.
@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['file_name', 'file_hash', 'uploaded_at']
    list_filter = ['uploaded_at']
    search_fields = ['file_name']
