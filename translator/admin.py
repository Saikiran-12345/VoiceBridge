from django.contrib import admin

from .models import TranslationHistory


@admin.register(TranslationHistory)
class TranslationHistoryAdmin(admin.ModelAdmin):
    list_display = ('source_language', 'target_language', 'original_text', 'translated_text', 'created_at')
    list_filter = ('source_language', 'target_language', 'created_at')
    search_fields = ('original_text', 'translated_text')
