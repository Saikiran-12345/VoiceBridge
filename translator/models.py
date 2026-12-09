from django.db import models


class TranslationHistory(models.Model):
    """Stores translated phrases and conversation turns in SQLite."""

    source_language = models.CharField(max_length=10)
    target_language = models.CharField(max_length=10)
    original_text = models.TextField()
    translated_text = models.TextField()
    speaker_label = models.CharField(max_length=32, blank=True, default='Single Mode')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Translation histories'

    def __str__(self):
        return f'{self.source_language} -> {self.target_language}: {self.original_text[:40]}'
