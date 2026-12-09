"""
Translation module for VoiceBridge.

Provides a two-tier translation engine supporting Telugu, Hindi, Tamil, and
English across all 12 directional pairs:
1. Instant offline phrasebook lookup for common and emergency phrases.
2. Online translation fallback (via Google Translate gtx endpoint and
   deep-translator's MyMemoryTranslator) for any custom sentence.
"""

import re
from dataclasses import dataclass, field

import requests
from deep_translator import MyMemoryTranslator

SUPPORTED_LANGUAGES = {
    'te': {'name': 'Telugu', 'native_name': 'తెలుగు', 'speech_code': 'te-IN', 'mymemory_code': 'te-IN'},
    'hi': {'name': 'Hindi', 'native_name': 'हिन्दी', 'speech_code': 'hi-IN', 'mymemory_code': 'hi-IN'},
    'ta': {'name': 'Tamil', 'native_name': 'தமிழ்', 'speech_code': 'ta-IN', 'mymemory_code': 'ta-IN'},
    'en': {'name': 'English', 'native_name': 'English', 'speech_code': 'en-US', 'mymemory_code': 'en-GB'},
}

CATEGORY_LABELS = {
    'general': 'General Communication',
    'medical': 'Medical Emergencies',
    'directions': 'Asking for Directions',
    'railway': 'Railway Stations',
    'hotels': 'Hotels',
    'transportation': 'Transportation',
    'food_shopping': 'Food & Shopping',
}

# Canonical phrase entries shared across the translator, quick-phrases, and emergency pages.
PHRASE_ENTRIES = [
    # General communication
    {
        'category': 'general',
        'en': 'Hello',
        'te': 'నమస్కారం',
        'hi': 'नमस्ते',
        'ta': 'வணக்கம்',
    },
    {
        'category': 'general',
        'en': 'Good morning',
        'te': 'శుభోదయం',
        'hi': 'सुप्रभात',
        'ta': 'காலை வணக்கம்',
    },
    {
        'category': 'general',
        'en': 'Good afternoon',
        'te': 'శుభ మధ్యాహ్నం',
        'hi': 'शुभ दोपहर',
        'ta': 'மதிய வணக்கம்',
    },
    {
        'category': 'general',
        'en': 'Good evening',
        'te': 'శుభ సాయంత్రం',
        'hi': 'शुभ संध्या',
        'ta': 'மாலை வணக்கம்',
    },
    {
        'category': 'general',
        'en': 'Good night',
        'te': 'శుభ రాత్రి',
        'hi': 'शुभ रात्रि',
        'ta': 'இனிய இரவு',
    },
    {
        'category': 'general',
        'en': 'How are you?',
        'te': 'మీరు ఎలా ఉన్నారు?',
        'hi': 'आप कैसे हैं?',
        'ta': 'நீங்கள் எப்படி இருக்கிறீர்கள்?',
    },
    {
        'category': 'general',
        'en': 'I am fine',
        'te': 'నేను బాగున్నాను',
        'hi': 'मैं ठीक हूँ',
        'ta': 'நான் நலமாக இருக்கிறேன்',
    },
    {
        'category': 'general',
        'en': 'Thank you',
        'te': 'ధన్యవాదాలు',
        'hi': 'धन्यवाद',
        'ta': 'நன்றி',
    },
    {
        'category': 'general',
        'en': 'Thank you very much',
        'te': 'చాలా ధన్యవాదాలు',
        'hi': 'बहुत-बहुत धन्यवाद',
        'ta': 'மிக்க நன்றி',
    },
    {
        'category': 'general',
        'en': 'Please',
        'te': 'దయచేసి',
        'hi': 'कृपया',
        'ta': 'தயவுசெய்து',
    },
    {
        'category': 'general',
        'en': 'Excuse me',
        'te': 'క్షమించండి',
        'hi': 'माफ़ कीजिए',
        'ta': 'மன்னிக்கவும்',
    },
    {
        'category': 'general',
        'en': 'Yes',
        'te': 'అవును',
        'hi': 'हाँ',
        'ta': 'ஆம்',
    },
    {
        'category': 'general',
        'en': 'No',
        'te': 'కాదు',
        'hi': 'नहीं',
        'ta': 'இல்லை',
    },
    {
        'category': 'general',
        'en': 'What is your name?',
        'te': 'మీ పేరు ఏమిటి?',
        'hi': 'आपका नाम क्या है?',
        'ta': 'உங்கள் பெயர் என்ன?',
    },
    {
        'category': 'general',
        'en': 'I do not understand',
        'te': 'నాకు అర్థం కావడం లేదు',
        'hi': 'मुझे समझ नहीं आ रहा है',
        'ta': 'எனக்குப் புரியவில்லை',
    },
    {
        'category': 'general',
        'en': 'Please speak slowly',
        'te': 'దయచేసి నెమ్మదిగా మాట్లాడండి',
        'hi': 'कृपया धीरे बोलिए',
        'ta': 'தயவுசெய்து மெதுவாகப் பேசுங்கள்',
    },
    {
        'category': 'general',
        'en': 'Can you help me?',
        'te': 'మీరు నాకు సహాయం చేయగలరా?',
        'hi': 'क्या आप मेरी मदद कर सकते हैं?',
        'ta': 'நீங்கள் எனக்கு உதவ முடியுமா?',
    },
    {
        'category': 'general',
        'en': 'Nice to meet you',
        'te': 'మిమ్మల్ని కలవడం చాలా ఆనందంగా ఉంది',
        'hi': 'आपसे मिलकर खुशी हुई',
        'ta': 'உங்களைச் சந்தித்ததில் மகிழ்ச்சி',
    },
    {
        'category': 'general',
        'en': 'Goodbye',
        'te': 'వెళ్ళి వస్తాను',
        'hi': 'अलविदा',
        'ta': 'போய் வருகிறேன்',
    },

    # Medical emergencies
    {
        'category': 'medical',
        'en': 'Help me',
        'te': 'నాకు సహాయం చేయండి',
        'hi': 'मेरी मदद कीजिए',
        'ta': 'எனக்கு உதவுங்கள்',
    },
    {
        'category': 'medical',
        'en': 'Call an ambulance',
        'te': 'అంబులెన్స్‌కు కాల్ చేయండి',
        'hi': 'एम्बुलेंस को कॉल कीजिए',
        'ta': 'ஆம்புலன்ஸுக்கு அழைக்கவும்',
    },
    {
        'category': 'medical',
        'en': 'I need a doctor',
        'te': 'నాకు డాక్టర్ కావాలి',
        'hi': 'मुझे डॉक्टर की ज़रूरत है',
        'ta': 'எனக்கு மருத்துவர் தேவை',
    },
    {
        'category': 'medical',
        'en': 'Where is the nearest hospital?',
        'te': 'దగ్గరలో ఉన్న ఆసుపత్రి ఎక్కడ ఉంది?',
        'hi': 'सबसे नज़दीकी अस्पताल कहाँ है?',
        'ta': 'அருகிலுள்ள மருத்துவமனை எங்கே உள்ளது?',
    },
    {
        'category': 'medical',
        'en': 'Where is a medical shop?',
        'te': 'మెడికల్ షాప్ ఎక్కడ ఉంది?',
        'hi': 'दवाई की दुकान कहाँ है?',
        'ta': 'மருந்தகம் எங்கே உள்ளது?',
    },
    {
        'category': 'medical',
        'en': 'I am not feeling well',
        'te': 'నాకు ఆరోగ్యం బాగోలేదు',
        'hi': 'मेरी तबीयत ठीक नहीं है',
        'ta': 'எனக்கு உடல்நிலை சரியில்லை',
    },
    {
        'category': 'medical',
        'en': 'It is a medical emergency',
        'te': 'ఇది వైద్య అత్యవసర పరిస్థితి',
        'hi': 'यह एक मेडिकल इमरजेंसी है',
        'ta': 'இது மருத்துவ அவசரநிலை',
    },
    {
        'category': 'medical',
        'en': 'Please call the police',
        'te': 'దయచేసి పోలీసులకు కాల్ చేయండి',
        'hi': 'कृपया पुलिस को कॉल कीजिए',
        'ta': 'தயவுசெய்து காவல்துறையை அழைக்கவும்',
    },

    # Asking for directions
    {
        'category': 'directions',
        'en': 'Where is the restroom?',
        'te': 'వాష్‌రూమ్ ఎక్కడ ఉంది?',
        'hi': 'वॉशरूम कहाँ है?',
        'ta': 'கழிவறை எங்கே உள்ளது?',
    },
    {
        'category': 'directions',
        'en': 'I am lost',
        'te': 'నేను దారి తప్పిపోయాను',
        'hi': 'मैं रास्ता भटक गया हूँ',
        'ta': 'நான் வழி தவறிவிட்டேன்',
    },
    {
        'category': 'directions',
        'en': 'How do I get to the city center?',
        'te': 'నగర కేంద్రానికి ఎలా వెళ్ళాలి?',
        'hi': 'शहर के केंद्र तक कैसे पहुँचें?',
        'ta': 'நகர மையத்திற்கு எப்படிச் செல்வது?',
    },
    {
        'category': 'directions',
        'en': 'Where is the nearest ATM?',
        'te': 'దగ్గరలో ఉన్న ఏటీఎం ఎక్కడ ఉంది?',
        'hi': 'नज़दीकी एटीएम कहाँ है?',
        'ta': 'அருகிலுள்ள ஏடிஎம் எங்கே உள்ளது?',
    },
    {
        'category': 'directions',
        'en': 'Turn left',
        'te': 'ఎడమవైపు తిరగండి',
        'hi': 'बाएँ मुड़िए',
        'ta': 'இடதுபுறம் திரும்புங்கள்',
    },
    {
        'category': 'directions',
        'en': 'Turn right',
        'te': 'కుడివైపు తిరగండి',
        'hi': 'दाएँ मुड़िए',
        'ta': 'வலதுபுறம் திரும்புங்கள்',
    },
    {
        'category': 'directions',
        'en': 'Go straight',
        'te': 'నేరుగా వెళ్ళండి',
        'hi': 'सीधे जाइए',
        'ta': 'நேராகச் செல்லுங்கள்',
    },
    {
        'category': 'directions',
        'en': 'Is it far from here?',
        'te': 'ఇక్కడి నుండి అది దూరంగా ఉందా?',
        'hi': 'क्या यह यहाँ से दूर है?',
        'ta': 'இது இங்கிருந்து தூரமா?',
    },

    # Railway stations
    {
        'category': 'railway',
        'en': 'Where is the railway station?',
        'te': 'రైల్వే స్టేషన్ ఎక్కడ ఉంది?',
        'hi': 'रेलवे स्टेशन कहाँ है?',
        'ta': 'ரயில் நிலையம் எங்கே உள்ளது?',
    },
    {
        'category': 'railway',
        'en': 'Where is the ticket counter?',
        'te': 'టికెట్ కౌంటర్ ఎక్కడ ఉంది?',
        'hi': 'टिकट काउंटर कहाँ है?',
        'ta': 'டிக்கெட் கவுண்டர் எங்கே உள்ளது?',
    },
    {
        'category': 'railway',
        'en': 'Which platform is the train on?',
        'te': 'రైలు ఏ ప్లాట్‌ఫారమ్‌పై వస్తుంది?',
        'hi': 'ट्रेन किस प्लेटफॉर्म पर आएगी?',
        'ta': 'ரயில் எந்த நடைமேடையில் வரும்?',
    },
    {
        'category': 'railway',
        'en': 'When does the train arrive?',
        'te': 'రైలు ఎప్పుడు వస్తుంది?',
        'hi': 'ट्रेन कब आएगी?',
        'ta': 'ரயில் எப்போது வரும்?',
    },
    {
        'category': 'railway',
        'en': 'When does the train depart?',
        'te': 'రైలు ఎప్పుడు బయలుదేరుతుంది?',
        'hi': 'ट्रेन कब छूटेगी?',
        'ta': 'ரயில் எப்போது புறப்படும்?',
    },
    {
        'category': 'railway',
        'en': 'One ticket to Hyderabad, please',
        'te': 'హైదరాబాద్‌కు ఒక టికెట్ ఇవ్వండి',
        'hi': 'कृपया हैदराबाद के लिए एक टिकट दीजिए',
        'ta': 'தயவுசெய்து ஹைதராபாத்திற்கு ஒரு டிக்கெட் கொடுங்கள்',
    },

    # Hotels
    {
        'category': 'hotels',
        'en': 'I have a room reservation',
        'te': 'నాకు గది రిజర్వేషన్ ఉంది',
        'hi': 'मेरे पास कमरे का रिज़र्वेशन है',
        'ta': 'எனக்கு அறை முன்பதிவு உள்ளது',
    },
    {
        'category': 'hotels',
        'en': 'Do you have any available rooms?',
        'te': 'మీ దగ్గర ఖాళీ గదులు ఉన్నాయా?',
        'hi': 'क्या आपके पास कोई खाली कमरा है?',
        'ta': 'உங்களிடம் காலி அறைகள் உள்ளதா?',
    },
    {
        'category': 'hotels',
        'en': 'What is the room price per night?',
        'te': 'ఒక రాత్రికి గది ధర ఎంత?',
        'hi': 'एक रात के लिए कमरे का किराया कितना है?',
        'ta': 'ஒரு இரவுக்கு அறை வாடகை எவ்வளவு?',
    },
    {
        'category': 'hotels',
        'en': 'Where is the dining hall?',
        'te': 'భోజనశాల ఎక్కడ ఉంది?',
        'hi': 'डाइनिंग हॉल कहाँ है?',
        'ta': 'உணவருந்தும் கூடம் எங்கே உள்ளது?',
    },
    {
        'category': 'hotels',
        'en': 'Can I have the room key?',
        'te': 'నాకు గది తాళం ఇవ్వగలరా?',
        'hi': 'क्या मुझे कमरे की चाबी मिल सकती है?',
        'ta': 'அறை சாவியைத் தர முடியுமா?',
    },
    {
        'category': 'hotels',
        'en': 'What is the Wi-Fi password?',
        'te': 'వై-ఫై పాస్‌వర్డ్ ఏమిటి?',
        'hi': 'वाई-फ़ाई का पासवर्ड क्या है?',
        'ta': 'வை-ஃபை கடவுச்சொல் என்ன?',
    },

    # Transportation
    {
        'category': 'transportation',
        'en': 'Where is the bus stand?',
        'te': 'బస్ స్టాండ్ ఎక్కడ ఉంది?',
        'hi': 'बस स्टैंड कहाँ है?',
        'ta': 'பேருந்து நிலையம் எங்கே உள்ளது?',
    },
    {
        'category': 'transportation',
        'en': 'Does this bus go to the airport?',
        'te': 'ఈ బస్సు విమానాశ్రయానికి వెళ్తుందా?',
        'hi': 'क्या यह बस एयरपोर्ट जाती है?',
        'ta': 'இந்தப் பேருந்து விமான நிலையத்திற்குச் செல்லுமா?',
    },
    {
        'category': 'transportation',
        'en': 'How much is the auto fare?',
        'te': 'ఆటో ఛార్జీ ఎంత?',
        'hi': 'ऑटो का किराया कितना है?',
        'ta': 'ஆட்டோ கட்டணம் எவ்வளவு?',
    },
    {
        'category': 'transportation',
        'en': 'Please stop here',
        'te': 'దయచేసి ఇక్కడ ఆపండి',
        'hi': 'कृपया यहाँ रोकिए',
        'ta': 'தயவுசெய்து இங்கே நிறுத்துங்கள்',
    },
    {
        'category': 'transportation',
        'en': 'Take me to this address',
        'te': 'నన్ను ఈ చిరునామాకు తీసుకెళ్ళండి',
        'hi': 'मुझे इस पते पर ले चलिए',
        'ta': 'என்னை இந்த முகவரிக்கு அழைத்துச் செல்லுங்கள்',
    },
    {
        'category': 'transportation',
        'en': 'Where can I find a taxi?',
        'te': 'నాకు టాక్సీ ఎక్కడ దొరుకుతుంది?',
        'hi': 'मुझे टैक्सी कहाँ मिल सकती है?',
        'ta': 'எனக்கு டாக்ஸி எங்கே கிடைக்கும்?',
    },

    # Food & shopping
    {
        'category': 'food_shopping',
        'en': 'I need water',
        'te': 'నాకు నీళ్ళు కావాలి',
        'hi': 'मुझे पानी चाहिए',
        'ta': 'எனக்குத் தண்ணீர் வேண்டும்',
    },
    {
        'category': 'food_shopping',
        'en': 'I am hungry',
        'te': 'నాకు ఆకలిగా ఉంది',
        'hi': 'मुझे भूख लगी है',
        'ta': 'எனக்குப் பசிக்கிறது',
    },
    {
        'category': 'food_shopping',
        'en': 'Do you have vegetarian food?',
        'te': 'మీ దగ్గర శాకాహార భోజనం ఉందా?',
        'hi': 'क्या आपके पास शाकाहारी खाना है?',
        'ta': 'உங்களிடம் சைவ உணவு உள்ளதா?',
    },
    {
        'category': 'food_shopping',
        'en': 'Make it less spicy, please',
        'te': 'దయచేసి కారం తక్కువగా చేయండి',
        'hi': 'कृपया कम तीखा बनाइए',
        'ta': 'தயவுசெய்து காரம் குறைவாகச் செய்யுங்கள்',
    },
    {
        'category': 'food_shopping',
        'en': 'Please bring the bill',
        'te': 'దయచేసి బిల్లు తీసుకురండి',
        'hi': 'कृपया बिल ले आइए',
        'ta': 'தயவுசெய்து பில் கொண்டு வாருங்கள்',
    },
    {
        'category': 'food_shopping',
        'en': 'How much does this cost?',
        'te': 'దీని ధర ఎంత?',
        'hi': 'इसकी कीमत कितनी है?',
        'ta': 'இதன் விலை என்ன?',
    },
]

# Maps common aliases in a source language to the canonical English phrase key
# so every alias resolves uniformly across all target languages.
LANGUAGE_ALIASES = {
    'en': {
        'hi': 'Hello',
        'sorry': 'Excuse me',
        'thanks': 'Thank you',
        'where is the washroom': 'Where is the restroom?',
        'where is the pharmacy': 'Where is a medical shop?',
        'what is the wifi password': 'What is the Wi-Fi password?',
        'i am not well': 'I am not feeling well',
        'water please': 'I need water',
        'bill please': 'Please bring the bill',
    },
    'te': {
        'హలో': 'Hello',
        'సారీ': 'Excuse me',
        'థాంక్స్': 'Thank you',
    },
    'hi': {
        'हेलो': 'Hello',
        'सॉरी': 'Excuse me',
        'शुक्रिया': 'Thank you',
        'माफ कीजिए': 'Excuse me',
        'वाइफाई पासवर्ड क्या है': 'What is the Wi-Fi password?',
    },
    'ta': {
        'ஹலோ': 'Hello',
        'சாரி': 'Excuse me',
        'ரொம்ப நன்றி': 'Thank you very much',
    },
}


@dataclass(frozen=True)
class TranslationResult:
    success: bool
    translated_text: str = ''
    error_message: str = ''
    suggestions: list[str] = field(default_factory=list)
    source_type: str = ''


def normalize_phrase(text: str) -> str:
    """Normalize whitespace, letter casing, and trailing punctuation for matching."""
    cleaned = re.sub(r'\s+', ' ', text.strip().lower())
    return cleaned.strip(".,!?;:\"'`।")


def _build_phrasebook():
    """Build normalized directional dictionaries for every supported language pair."""
    lang_codes = list(SUPPORTED_LANGUAGES.keys())
    phrasebook = {
        (src, tgt): {}
        for src in lang_codes
        for tgt in lang_codes
        if src != tgt
    }

    entries_by_en = {}
    for entry in PHRASE_ENTRIES:
        entries_by_en[normalize_phrase(entry['en'])] = entry
        for src in lang_codes:
            src_norm = normalize_phrase(entry[src])
            for tgt in lang_codes:
                if src != tgt:
                    phrasebook[(src, tgt)].setdefault(src_norm, entry[tgt])

    for src, aliases in LANGUAGE_ALIASES.items():
        for alias_text, canonical_en in aliases.items():
            entry = entries_by_en.get(normalize_phrase(canonical_en))
            if not entry:
                continue
            alias_norm = normalize_phrase(alias_text)
            for tgt in lang_codes:
                if src != tgt:
                    phrasebook[(src, tgt)].setdefault(alias_norm, entry[tgt])

    return phrasebook


PHRASEBOOK = _build_phrasebook()


def suggest_phrases(text: str, source_lang: str, limit: int = 3) -> list[str]:
    """Suggest up to `limit` supported phrases sharing keywords with `text`."""
    tokens = [tok for tok in normalize_phrase(text).split(' ') if len(tok) >= 3]
    if not tokens:
        return []

    scored = []
    for entry in PHRASE_ENTRIES:
        candidate = entry.get(source_lang, '')
        candidate_norm = normalize_phrase(candidate)
        hits = sum(1 for tok in tokens if tok in candidate_norm)
        if hits > 0:
            scored.append((hits, candidate))

    scored.sort(key=lambda item: (-item[0], len(item[1])))
    return [phrase for _, phrase in scored[:limit]]


def _translate_online(text: str, source_lang: str, target_lang: str) -> str:
    """
    Translate arbitrary text using an online translation provider.

    Tries the lightweight Google Translate JSON endpoint first and falls back to
    deep-translator's MyMemoryTranslator. Raises an exception if unavailable.
    """
    try:
        response = requests.get(
            'https://translate.googleapis.com/translate_a/single',
            params={
                'client': 'gtx',
                'sl': source_lang,
                'tl': target_lang,
                'dt': 't',
                'q': text,
            },
            timeout=8,
        )
        response.raise_for_status()
        data = response.json()
        if isinstance(data, list) and data and isinstance(data[0], list):
            translated = ''.join(part[0] for part in data[0] if part and part[0]).strip()
            if translated:
                return translated
    except Exception:
        pass

    src_mm = SUPPORTED_LANGUAGES[source_lang]['mymemory_code']
    tgt_mm = SUPPORTED_LANGUAGES[target_lang]['mymemory_code']
    translated = MyMemoryTranslator(source=src_mm, target=tgt_mm).translate(text)
    if translated and translated.strip():
        return translated.strip()

    raise ValueError('Empty translation returned by online provider.')


def translate_phrase(text: str, source_lang: str, target_lang: str) -> TranslationResult:
    """
    Translate any user phrase or sentence.

    Checks the offline phrasebook first for instant, guaranteed translations.
    For arbitrary sentences outside the phrasebook, falls back to the online
    translation provider and returns an honest error if offline.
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
    phrasebook_match = pair_dict.get(normalized)
    if phrasebook_match:
        return TranslationResult(
            success=True,
            translated_text=phrasebook_match,
            source_type='phrasebook',
        )

    try:
        online_translated = _translate_online(text.strip(), source_lang, target_lang)
        return TranslationResult(
            success=True,
            translated_text=online_translated,
            source_type='online',
        )
    except Exception:
        suggestions = suggest_phrases(text, source_lang)
        return TranslationResult(
            success=False,
            error_message=(
                'Phrase is not in the offline phrasebook, and the online translation '
                'service could not be reached. Please check your internet connection.'
            ),
            suggestions=suggestions,
        )


def get_grouped_emergency_phrases():
    """Return phrase entries grouped by category for the emergency phrases page."""
    grouped = []
    for key, label in CATEGORY_LABELS.items():
        items = [entry for entry in PHRASE_ENTRIES if entry['category'] == key]
        grouped.append({'key': key, 'label': label, 'phrases': items})
    return grouped
