"""
Translation module for VoiceBridge.

Provides an isolated, offline Telugu <-> English phrasebook engine.
Structured so additional languages (e.g., Hindi) or an external
translation provider can be plugged in cleanly later.
"""

import re
from dataclasses import dataclass

SUPPORTED_LANGUAGES = {
    'te': {'name': 'Telugu', 'native_name': 'తెలుగు', 'speech_code': 'te-IN'},
    'en': {'name': 'English', 'native_name': 'English', 'speech_code': 'en-US'},
}

CATEGORY_LABELS = {
    'general': 'General Communication',
    'medical': 'Medical Emergencies',
    'directions': 'Asking for Directions',
    'railway': 'Railway Stations',
    'hotels': 'Hotels',
    'transportation': 'Transportation',
}

# Canonical phrase entries shared by both the translator and emergency pages.
PHRASE_ENTRIES = [
    # General communication
    {'category': 'general', 'en': 'Hello', 'te': 'నమస్కారం'},
    {'category': 'general', 'en': 'Good morning', 'te': 'శుభోదయం'},
    {'category': 'general', 'en': 'Good afternoon', 'te': 'శుభ మధ్యాహ్నం'},
    {'category': 'general', 'en': 'Good evening', 'te': 'శుభ సాయంత్రం'},
    {'category': 'general', 'en': 'Good night', 'te': 'శుభ రాత్రి'},
    {'category': 'general', 'en': 'How are you?', 'te': 'మీరు ఎలా ఉన్నారు?'},
    {'category': 'general', 'en': 'I am fine', 'te': 'నేను బాగున్నాను'},
    {'category': 'general', 'en': 'Thank you', 'te': 'ధన్యవాదాలు'},
    {'category': 'general', 'en': 'Thank you very much', 'te': 'చాలా ధన్యవాదాలు'},
    {'category': 'general', 'en': 'Please', 'te': 'దయచేసి'},
    {'category': 'general', 'en': 'Excuse me', 'te': 'క్షమించండి'},
    {'category': 'general', 'en': 'Yes', 'te': 'అవును'},
    {'category': 'general', 'en': 'No', 'te': 'కాదు'},
    {'category': 'general', 'en': 'What is your name?', 'te': 'మీ పేరు ఏమిటి?'},
    {'category': 'general', 'en': 'I do not understand', 'te': 'నాకు అర్థం కావడం లేదు'},
    {'category': 'general', 'en': 'Please speak slowly', 'te': 'దయచేసి నెమ్మదిగా మాట్లాడండి'},
    {'category': 'general', 'en': 'Can you help me?', 'te': 'మీరు నాకు సహాయం చేయగలరా?'},
    {'category': 'general', 'en': 'Nice to meet you', 'te': 'మిమ్మల్ని కలవడం చాలా ఆనందంగా ఉంది'},
    {'category': 'general', 'en': 'I need water', 'te': 'నాకు నీళ్ళు కావాలి'},
    {'category': 'general', 'en': 'How much does this cost?', 'te': 'దీని ధర ఎంత?'},
    {'category': 'general', 'en': 'I am hungry', 'te': 'నాకు ఆకలిగా ఉంది'},
    {'category': 'general', 'en': 'Goodbye', 'te': 'వెళ్ళి వస్తాను'},

    # Medical emergencies
    {'category': 'medical', 'en': 'Help me', 'te': 'నాకు సహాయం చేయండి'},
    {'category': 'medical', 'en': 'Call an ambulance', 'te': 'అంబులెన్స్‌కు కాల్ చేయండి'},
    {'category': 'medical', 'en': 'I need a doctor', 'te': 'నాకు డాక్టర్ కావాలి'},
    {'category': 'medical', 'en': 'Where is the nearest hospital?', 'te': 'దగ్గరలో ఉన్న ఆసుపత్రి ఎక్కడ ఉంది?'},
    {'category': 'medical', 'en': 'I am not feeling well', 'te': 'నాకు ఆరోగ్యం బాగోలేదు'},
    {'category': 'medical', 'en': 'It is a medical emergency', 'te': 'ఇది వైద్య అత్యవసర పరిస్థితి'},
    {'category': 'medical', 'en': 'Please call the police', 'te': 'దయచేసి పోలీసులకు కాల్ చేయండి'},

    # Asking for directions
    {'category': 'directions', 'en': 'Where is the restroom?', 'te': 'వాష్‌రూమ్ ఎక్కడ ఉంది?'},
    {'category': 'directions', 'en': 'I am lost', 'te': 'నేను దారి తప్పిపోయాను'},
    {'category': 'directions', 'en': 'How do I get to the city center?', 'te': 'నగర కేంద్రానికి ఎలా వెళ్ళాలి?'},
    {'category': 'directions', 'en': 'Turn left', 'te': 'ఎడమవైపు తిరగండి'},
    {'category': 'directions', 'en': 'Turn right', 'te': 'కుడివైపు తిరగండి'},
    {'category': 'directions', 'en': 'Go straight', 'te': 'నేరుగా వెళ్ళండి'},
    {'category': 'directions', 'en': 'Is it far from here?', 'te': 'ఇక్కడి నుండి అది దూరంగా ఉందా?'},

    # Railway stations
    {'category': 'railway', 'en': 'Where is the railway station?', 'te': 'రైల్వే స్టేషన్ ఎక్కడ ఉంది?'},
    {'category': 'railway', 'en': 'Where is the ticket counter?', 'te': 'టికెట్ కౌంటర్ ఎక్కడ ఉంది?'},
    {'category': 'railway', 'en': 'Which platform is the train on?', 'te': 'రైలు ఏ ప్లాట్‌ఫారమ్‌పై వస్తుంది?'},
    {'category': 'railway', 'en': 'When does the train arrive?', 'te': 'రైలు ఎప్పుడు వస్తుంది?'},
    {'category': 'railway', 'en': 'When does the train depart?', 'te': 'రైలు ఎప్పుడు బయలుదేరుతుంది?'},
    {'category': 'railway', 'en': 'One ticket to Hyderabad, please', 'te': 'హైదరాబాద్‌కు ఒక టికెట్ ఇవ్వండి'},

    # Hotels
    {'category': 'hotels', 'en': 'I have a room reservation', 'te': 'నాకు గది రిజర్వేషన్ ఉంది'},
    {'category': 'hotels', 'en': 'Do you have any available rooms?', 'te': 'మీ దగ్గర ఖాళీ గదులు ఉన్నాయా?'},
    {'category': 'hotels', 'en': 'What is the room price per night?', 'te': 'ఒక రాత్రికి గది ధర ఎంత?'},
    {'category': 'hotels', 'en': 'Where is the dining hall?', 'te': 'భోజనశాల ఎక్కడ ఉంది?'},
    {'category': 'hotels', 'en': 'Can I have the room key?', 'te': 'నాకు గది తాళం ఇవ్వగలరా?'},
    {'category': 'hotels', 'en': 'What is the Wi-Fi password?', 'te': 'వై-ఫై పాస్‌వర్డ్ ఏమిటి?'},

    # Transportation
    {'category': 'transportation', 'en': 'Where is the bus stand?', 'te': 'బస్ స్టాండ్ ఎక్కడ ఉంది?'},
    {'category': 'transportation', 'en': 'Does this bus go to the airport?', 'te': 'ఈ బస్సు విమానాశ్రయానికి వెళ్తుందా?'},
    {'category': 'transportation', 'en': 'How much is the auto fare?', 'te': 'ఆటో ఛార్జీ ఎంత?'},
    {'category': 'transportation', 'en': 'Please stop here', 'te': 'దయచేసి ఇక్కడ ఆపండి'},
    {'category': 'transportation', 'en': 'Take me to this address', 'te': 'నన్ను ఈ చిరునామాకు తీసుకెళ్ళండి'},
    {'category': 'transportation', 'en': 'Where can I find a taxi?', 'te': 'నాకు టాక్సీ ఎక్కడ దొరుకుతుంది?'},
]

# Common aliases that normalize to an existing entry without duplicating emergency cards.
EXTRA_ALIASES = {
    ('en', 'te'): {
        'hi': 'నమస్కారం',
        'sorry': 'క్షమించండి',
        'thanks': 'ధన్యవాదాలు',
        'where is the washroom': 'వాష్‌రూమ్ ఎక్కడ ఉంది?',
        'what is the wifi password': 'వై-ఫై పాస్‌వర్డ్ ఏమిటి?',
        'i am not well': 'నాకు ఆరోగ్యం బాగోలేదు',
    },
    ('te', 'en'): {
        'హలో': 'Hello',
        'సారీ': 'Sorry',
    },
}


@dataclass(frozen=True)
class TranslationResult:
    success: bool
    translated_text: str = ''
    error_message: str = ''


def normalize_phrase(text: str) -> str:
    """Normalize whitespace, letter casing, and trailing punctuation for matching."""
    cleaned = re.sub(r'\s+', ' ', text.strip().lower())
    return cleaned.strip(".,!?;:\"'`।")


def _build_phrasebook():
    """Build normalized directional dictionaries for all configured language pairs."""
    phrasebook = {
        ('en', 'te'): {},
        ('te', 'en'): {},
    }

    for entry in PHRASE_ENTRIES:
        en_norm = normalize_phrase(entry['en'])
        te_norm = normalize_phrase(entry['te'])
        phrasebook[('en', 'te')].setdefault(en_norm, entry['te'])
        phrasebook[('te', 'en')].setdefault(te_norm, entry['en'])

    for pair, aliases in EXTRA_ALIASES.items():
        for src_text, tgt_text in aliases.items():
            phrasebook[pair].setdefault(normalize_phrase(src_text), tgt_text)

    return phrasebook


PHRASEBOOK = _build_phrasebook()


def translate_phrase(text: str, source_lang: str, target_lang: str) -> TranslationResult:
    """
    Translate a supported phrase using the offline phrasebook.

    Returns an honest error message if the language pair or phrase is unsupported.
    """
    if not text or not text.strip():
        return TranslationResult(
            success=False,
            error_message='Please speak or enter a phrase before translating.',
        )

    if source_lang not in SUPPORTED_LANGUAGES or target_lang not in SUPPORTED_LANGUAGES:
        return TranslationResult(
            success=False,
            error_message='Selected language is not supported yet.',
        )

    if source_lang == target_lang:
        return TranslationResult(
            success=False,
            error_message='Source and target languages must be different.',
        )

    pair_dict = PHRASEBOOK.get((source_lang, target_lang))
    if pair_dict is None:
        return TranslationResult(
            success=False,
            error_message='This language pair is not configured yet.',
        )

    normalized = normalize_phrase(text)
    translated = pair_dict.get(normalized)
    if not translated:
        return TranslationResult(
            success=False,
            error_message=(
                'Phrase not found in the offline Telugu-English phrasebook. '
                'Arbitrary sentences are not translated without an external engine.'
            ),
        )

    return TranslationResult(success=True, translated_text=translated)


def get_grouped_emergency_phrases():
    """Return phrase entries grouped by category for the emergency phrases page."""
    grouped = []
    for key, label in CATEGORY_LABELS.items():
        items = [entry for entry in PHRASE_ENTRIES if entry['category'] == key]
        grouped.append({'key': key, 'label': label, 'phrases': items})
    return grouped
