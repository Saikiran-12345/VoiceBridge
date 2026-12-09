import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .translation import SUPPORTED_LANGUAGES, translate_phrase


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
        },
    )


@require_POST
def translate_api(request):
    """Translate a supported phrase via JSON POST request."""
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

    result = translate_phrase(source_text, source_lang, target_lang)
    if not result.success:
        return JsonResponse(
            {'success': False, 'error': result.error_message},
            status=422,
        )

    return JsonResponse(
        {
            'success': True,
            'source_text': source_text,
            'translated_text': result.translated_text,
            'source_lang': source_lang,
            'target_lang': target_lang,
        }
    )


def history_view(request):
    """Render the conversation history page."""
    return render(request, 'history.html', {'active_page': 'history'})


def emergency_view(request):
    """Render the emergency phrases page."""
    return render(request, 'emergency.html', {'active_page': 'emergency'})
