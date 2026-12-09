from django.shortcuts import render

from .translation import SUPPORTED_LANGUAGES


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


def history_view(request):
    """Render the conversation history page."""
    return render(request, 'history.html', {'active_page': 'history'})


def emergency_view(request):
    """Render the emergency phrases page."""
    return render(request, 'emergency.html', {'active_page': 'emergency'})
