import json

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import TranslationHistory
from .translation import (
    CATEGORY_LABELS,
    PHRASE_ENTRIES,
    SUPPORTED_LANGUAGES,
    get_grouped_emergency_phrases,
    translate_phrase,
)


def home(request):
    """Render the VoiceBridge landing page."""
    return render(request, 'home.html', {'active_page': 'home'})


def translator_view(request):
    """Render the main voice translation interface."""
    return render(
        request,
        'translator.html',
        {
            'active_page': 'translator',
            'languages': SUPPORTED_LANGUAGES,
            'phrase_entries': PHRASE_ENTRIES,
            'category_labels': CATEGORY_LABELS,
        },
    )


@require_POST
def translate_api(request):
    """Translate a supported phrase via JSON POST and save it to SQLite history."""
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return JsonResponse(
            {'success': False, 'error': 'Invalid JSON request payload.'},
            status=400,
        )

    source_text = str(payload.get('text', '')).strip()
    source_lang = str(payload.get('source_lang', '')).strip()
    target_lang = str(payload.get('target_lang', '')).strip()
    speaker_label = str(payload.get('speaker', 'Single Mode')).strip()[:32] or 'Single Mode'

    result = translate_phrase(source_text, source_lang, target_lang)
    if not result.success:
        return JsonResponse(
            {
                'success': False,
                'error': result.error_message,
                'suggestions': result.suggestions,
            },
            status=422,
        )

    history_entry = TranslationHistory.objects.create(
        source_language=source_lang,
        target_language=target_lang,
        original_text=source_text,
        translated_text=result.translated_text,
        speaker_label=speaker_label,
    )

    return JsonResponse(
        {
            'success': True,
            'id': history_entry.id,
            'source_text': source_text,
            'translated_text': result.translated_text,
            'source_lang': source_lang,
            'target_lang': target_lang,
            'speaker': speaker_label,
            'translation_source': result.source_type,
        }
    )


def history_view(request):
    """Render saved translation history entries."""
    entries = TranslationHistory.objects.all()
    for entry in entries:
        entry.source_name = SUPPORTED_LANGUAGES.get(entry.source_language, {}).get('name', entry.source_language)
        entry.target_name = SUPPORTED_LANGUAGES.get(entry.target_language, {}).get('name', entry.target_language)

    return render(
        request,
        'history.html',
        {
            'active_page': 'history',
            'entries': entries,
            'languages': SUPPORTED_LANGUAGES,
        },
    )


@require_POST
def delete_history_entry(request, entry_id):
    """Delete a single translation history entry."""
    entry = get_object_or_404(TranslationHistory, pk=entry_id)
    entry.delete()
    messages.success(request, 'History entry deleted.')
    return redirect('translator:history')


@require_POST
def clear_history(request):
    """Delete all saved translation history entries."""
    deleted_count, _ = TranslationHistory.objects.all().delete()
    if deleted_count:
        messages.success(request, f'Cleared {deleted_count} history item(s).')
    else:
        messages.info(request, 'Conversation history is already empty.')
    return redirect('translator:history')


def emergency_view(request):
    """Render categorized emergency and travel phrases with audio playback."""
    categories = get_grouped_emergency_phrases()
    return render(
        request,
        'emergency.html',
        {
            'active_page': 'emergency',
            'categories': categories,
            'languages': SUPPORTED_LANGUAGES,
        },
    )
