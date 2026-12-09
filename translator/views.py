from django.shortcuts import render


def home(request):
    """Render the VoiceBridge home page."""
    return render(request, 'home.html')
