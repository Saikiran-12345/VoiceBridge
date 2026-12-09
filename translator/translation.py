"""
Translation module for VoiceBridge.

Keeps language metadata and translation logic isolated from views so an
offline phrasebook can be swapped or extended with a real translation
provider later (e.g., adding Hindi and other Indian languages).
"""

SUPPORTED_LANGUAGES = {
    'te': {'name': 'Telugu', 'native_name': 'తెలుగు', 'speech_code': 'te-IN'},
    'en': {'name': 'English', 'native_name': 'English', 'speech_code': 'en-US'},
}
