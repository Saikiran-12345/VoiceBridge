import json

from django.test import TestCase
from django.urls import reverse

from .models import TranslationHistory
from .translation import translate_phrase


class TranslationModuleTests(TestCase):
    def test_english_to_telugu_hindi_tamil(self):
        self.assertEqual(translate_phrase('Hello!', 'en', 'te').translated_text, 'నమస్కారం')
        self.assertEqual(translate_phrase('Hello!', 'en', 'hi').translated_text, 'नमस्ते')
        self.assertEqual(translate_phrase('Hello!', 'en', 'ta').translated_text, 'வணக்கம்')

    def test_cross_indian_language_translations(self):
        self.assertEqual(translate_phrase('ధన్యవాదాలు', 'te', 'hi').translated_text, 'धन्यवाद')
        self.assertEqual(translate_phrase('நன்றி', 'ta', 'te').translated_text, 'ధన్యవాదాలు')
        self.assertEqual(translate_phrase('मुझे पानी चाहिए', 'hi', 'ta').translated_text, 'எனக்குத் தண்ணீர் வேண்டும்')

    def test_unsupported_phrase_returns_honest_error_and_suggestions(self):
        result = translate_phrase('I urgently need the nearest hospital directions', 'en', 'hi')
        self.assertFalse(result.success)
        self.assertIn('not found in the offline phrasebook', result.error_message)
        self.assertIn('Where is the nearest hospital?', result.suggestions)

    def test_same_language_rejected(self):
        result = translate_phrase('Hello', 'en', 'en')
        self.assertFalse(result.success)
        self.assertEqual(result.error_message, 'Source and target languages must be different.')


class TranslateApiAndHistoryTests(TestCase):
    def test_pages_load(self):
        for route_name in ('translator:home', 'translator:translator', 'translator:history', 'translator:emergency'):
            response = self.client.get(reverse(route_name))
            self.assertEqual(response.status_code, 200)

    def test_translate_api_saves_history_for_hindi_and_tamil(self):
        response = self.client.post(
            reverse('translator:translate_api'),
            data=json.dumps(
                {
                    'text': 'How are you?',
                    'source_lang': 'en',
                    'target_lang': 'ta',
                    'speaker': 'Person A',
                }
            ),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload['success'])
        self.assertEqual(payload['translated_text'], 'நீங்கள் எப்படி இருக்கிறீர்கள்?')
        self.assertEqual(TranslationHistory.objects.count(), 1)
        entry = TranslationHistory.objects.first()
        self.assertEqual(entry.speaker_label, 'Person A')
        self.assertEqual(entry.target_language, 'ta')

    def test_translate_api_unsupported_phrase_returns_suggestions_and_does_not_save(self):
        response = self.client.post(
            reverse('translator:translate_api'),
            data=json.dumps({'text': 'Where is hospital right now', 'source_lang': 'en', 'target_lang': 'hi'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 422)
        payload = response.json()
        self.assertFalse(payload['success'])
        self.assertIn('Where is the nearest hospital?', payload['suggestions'])
        self.assertEqual(TranslationHistory.objects.count(), 0)

    def test_translate_api_invalid_json_returns_400(self):
        response = self.client.post(
            reverse('translator:translate_api'),
            data='not-valid-json',
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()['success'])

    def test_history_delete_and_clear(self):
        entry1 = TranslationHistory.objects.create(
            source_language='en',
            target_language='hi',
            original_text='Hello',
            translated_text='नमस्ते',
            speaker_label='Person A',
        )
        TranslationHistory.objects.create(
            source_language='ta',
            target_language='en',
            original_text='நன்றி',
            translated_text='Thank you',
            speaker_label='Person B',
        )

        history_resp = self.client.get(reverse('translator:history'))
        self.assertContains(history_resp, 'नमस्ते')
        self.assertContains(history_resp, 'Thank you')

        delete_resp = self.client.post(reverse('translator:delete_history_entry', args=[entry1.id]))
        self.assertEqual(delete_resp.status_code, 302)
        self.assertEqual(TranslationHistory.objects.count(), 1)

        clear_resp = self.client.post(reverse('translator:clear_history'))
        self.assertEqual(clear_resp.status_code, 302)
        self.assertEqual(TranslationHistory.objects.count(), 0)

    def test_emergency_categories_and_languages_present(self):
        response = self.client.get(reverse('translator:emergency'))
        for heading in (
            'Medical Emergencies',
            'Asking for Directions',
            'Railway Stations',
            'Hotels',
            'Transportation',
            'Food &amp; Shopping',
            'General Communication',
        ):
            self.assertContains(response, heading)
        self.assertContains(response, 'नमस्ते')
        self.assertContains(response, 'வணக்கம்')
