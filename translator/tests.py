import json

from django.test import TestCase
from django.urls import reverse

from .models import TranslationHistory
from .translation import translate_phrase


class TranslationModuleTests(TestCase):
    def test_english_to_telugu_phrase(self):
        result = translate_phrase('Hello!', 'en', 'te')
        self.assertTrue(result.success)
        self.assertEqual(result.translated_text, 'నమస్కారం')

    def test_telugu_to_english_phrase(self):
        result = translate_phrase('ధన్యవాదాలు', 'te', 'en')
        self.assertTrue(result.success)
        self.assertEqual(result.translated_text, 'Thank you')

    def test_unsupported_phrase_returns_honest_error(self):
        result = translate_phrase('Quantum mechanics lecture tomorrow', 'en', 'te')
        self.assertFalse(result.success)
        self.assertIn('not found in the offline Telugu-English phrasebook', result.error_message)

    def test_same_language_rejected(self):
        result = translate_phrase('Hello', 'en', 'en')
        self.assertFalse(result.success)
        self.assertEqual(result.error_message, 'Source and target languages must be different.')


class TranslateApiAndHistoryTests(TestCase):
    def test_pages_load(self):
        for route_name in ('translator:home', 'translator:translator', 'translator:history', 'translator:emergency'):
            response = self.client.get(reverse(route_name))
            self.assertEqual(response.status_code, 200)

    def test_translate_api_saves_history(self):
        response = self.client.post(
            reverse('translator:translate_api'),
            data=json.dumps(
                {
                    'text': 'How are you?',
                    'source_lang': 'en',
                    'target_lang': 'te',
                    'speaker': 'Person A',
                }
            ),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload['success'])
        self.assertEqual(payload['translated_text'], 'మీరు ఎలా ఉన్నారు?')
        self.assertEqual(TranslationHistory.objects.count(), 1)
        entry = TranslationHistory.objects.first()
        self.assertEqual(entry.speaker_label, 'Person A')
        self.assertEqual(entry.translated_text, 'మీరు ఎలా ఉన్నారు?')

    def test_translate_api_unsupported_phrase_does_not_save_history(self):
        response = self.client.post(
            reverse('translator:translate_api'),
            data=json.dumps({'text': 'Unknown random sentence', 'source_lang': 'en', 'target_lang': 'te'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 422)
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
            target_language='te',
            original_text='Hello',
            translated_text='నమస్కారం',
            speaker_label='Person A',
        )
        TranslationHistory.objects.create(
            source_language='te',
            target_language='en',
            original_text='ధన్యవాదాలు',
            translated_text='Thank you',
            speaker_label='Person B',
        )

        history_resp = self.client.get(reverse('translator:history'))
        self.assertContains(history_resp, 'నమస్కారం')
        self.assertContains(history_resp, 'Thank you')

        delete_resp = self.client.post(reverse('translator:delete_history_entry', args=[entry1.id]))
        self.assertEqual(delete_resp.status_code, 302)
        self.assertEqual(TranslationHistory.objects.count(), 1)

        clear_resp = self.client.post(reverse('translator:clear_history'))
        self.assertEqual(clear_resp.status_code, 302)
        self.assertEqual(TranslationHistory.objects.count(), 0)

    def test_emergency_categories_present(self):
        response = self.client.get(reverse('translator:emergency'))
        for heading in (
            'Medical Emergencies',
            'Asking for Directions',
            'Railway Stations',
            'Hotels',
            'Transportation',
            'General Communication',
        ):
            self.assertContains(response, heading)
