import json

from django.test import TestCase
from django.urls import reverse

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


class TranslateApiTests(TestCase):
    def test_translate_api_success(self):
        response = self.client.post(
            reverse('translator:translate_api'),
            data=json.dumps({'text': 'How are you?', 'source_lang': 'en', 'target_lang': 'te'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload['success'])
        self.assertEqual(payload['translated_text'], 'మీరు ఎలా ఉన్నారు?')

    def test_translate_api_unsupported_phrase(self):
        response = self.client.post(
            reverse('translator:translate_api'),
            data=json.dumps({'text': 'Unknown random sentence', 'source_lang': 'en', 'target_lang': 'te'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 422)
        payload = response.json()
        self.assertFalse(payload['success'])
        self.assertIn('phrasebook', payload['error'])
