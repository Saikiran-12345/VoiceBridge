# VoiceBridge – Breaking Language Barriers Through Voice

VoiceBridge is a Django web application designed to help two people who speak different languages communicate face-to-face using voice input, phrase translation, and audio playback. It supports **Telugu, Hindi, Tamil, and English** across all 12 language directions.

## Project Objectives

- Enable two-way voice-assisted communication across Telugu, Hindi, Tamil, and English speakers.
- Use browser-native speech APIs for microphone speech capture and spoken output without paid API keys.
- Combine an instant offline Python phrasebook (for common/emergency phrases) with online translation (for any custom sentence), while reporting clear errors when offline.
- Persist translation history locally using Django ORM and SQLite.
- Offer searchable quick-tap phrases and categorized emergency/travel phrases with instant voice playback.

## Features

- **Landing Page (`/`)**: Introduces VoiceBridge, its purpose, core features, and direct links to start translating or browse emergency phrases.
- **Voice Translator (`/translator/`)**:
  - Language selection across **Telugu (`te`)**, **Hindi (`hi`)**, **Tamil (`ta`)**, and **English (`en`)** with one-click swap.
  - Browser microphone recording via the **Web Speech API** with permission error handling and graceful fallback for unsupported browsers.
  - Two-tier Python translation via a CSRF-protected Django JSON endpoint (`/api/translate/`): instant offline phrasebook lookup first, followed by online translation (`requests` + `deep-translator`) for any custom sentence or phrase.
  - **Quick Phrases** browser with live search and category filtering—tap any phrase in your chosen source language to translate immediately.
  - Spoken output via the **SpeechSynthesis API** with Play, Stop, optional **Auto-speak translation**, and **Copy Text** controls.
- **Two-Person Conversation Mode**: Alternating `Person A` and `Person B` conversation bubbles that automatically flip translation direction after each turn.
- **Conversation History (`/history/`)**: Stores source language, target language, original text, translated text, speaker label, and timestamp in SQLite, with individual delete and clear-all actions.
- **Emergency & Everyday Phrases (`/emergency/`)**: Searchable, categorized phrases for Medical Emergencies, Asking for Directions, Railway Stations, Hotels, Transportation, Food & Shopping, and General Communication, with instant audio playback for English, Telugu, Hindi, and Tamil.

## Technology Stack

- **Backend**: Python 3.11+, Django 5.2
- **Database**: SQLite (Django ORM)
- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Browser Speech APIs**: Web Speech API (`SpeechRecognition` / `webkitSpeechRecognition`) and `window.speechSynthesis`
- **Version Control**: Git and GitHub

## Project Folder Structure

```text
VoiceBridge/
├── manage.py
├── requirements.txt
├── README.md
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── translator/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── migrations/
│   │   ├── __init__.py
│   │   └── 0001_initial.py
│   ├── models.py
│   ├── tests.py
│   ├── translation.py
│   ├── urls.py
│   └── views.py
├── templates/
│   ├── base.html
│   ├── home.html
│   ├── translator.html
│   ├── history.html
│   └── emergency.html
└── static/
    ├── css/
    │   └── style.css
    ├── js/
    │   └── translator.js
    └── images/
```

## Installation Instructions

1. Clone the repository:

   ```bash
   git clone https://github.com/Saikiran-12345/VoiceBridge.git
   cd VoiceBridge
   ```

2. Create and activate a Python virtual environment:

   On Windows (PowerShell):

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   On macOS/Linux:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Apply database migrations:

   ```bash
   python manage.py migrate
   ```

## How to Run the Django Server

Start the local development server:

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in a modern browser (Google Chrome or Microsoft Edge recommended for Web Speech API support).

To run the automated test suite and Django system checks:

```bash
python manage.py check
python manage.py test
```

## How to Use the Application

1. Open **Translator** from the navigation bar or click **Start Translating** on the home page.
2. Choose **Single Mode** or **Two-Person Mode**, and select any source and target language among Telugu, Hindi, Tamil, and English.
3. Click **Start Recording**, allow microphone permission when prompted, and speak a supported phrase—or type a phrase or tap any **Quick Phrase** chip below.
4. View the translated text, click **Play Translated Voice** (or enable **Auto-speak translation**), or click **Copy Text** to copy it.
5. In **Two-Person Mode**, each translated message is added as a `Person A` or `Person B` bubble and the active language direction automatically flips for the reply.
6. Visit **History** to review, replay, delete individual entries, or clear all saved translations.
7. Visit **Emergency Phrases** to search by keyword, filter by category, and play English, Telugu, Hindi, or Tamil phrases immediately.

## Browser Compatibility Limitations

- **Web Speech API (`SpeechRecognition`)**: Supported primarily in Chromium-based browsers (Chrome, Edge) over `localhost` or HTTPS. Firefox and some mobile browsers do not support `SpeechRecognition`; VoiceBridge displays a clear warning and allows typing or tapping Quick Phrases as a fallback.
- **SpeechSynthesis Voices**: English voices are available on most systems, while Telugu (`te-IN`), Hindi (`hi-IN`), and Tamil (`ta-IN`) voice availability depends on the operating system and browser voice packs installed. If a dedicated voice is missing, VoiceBridge notifies the user clearly.

## Current Translation Limitations

- Common and emergency phrases are matched instantly offline from `translator/translation.py`.
- Any custom or arbitrary sentence outside the offline phrasebook uses the online translation fallback (`requests` + `deep-translator`), which requires an active internet connection. When offline, VoiceBridge returns an honest error message and keyword suggestions instead of fake translations.

## Future Enhancements

- Add more Indian languages (Kannada, Malayalam, Marathi, Bengali) to `translator/translation.py`.
- Integrate an approved open-source or cloud translation provider behind the existing `translate_phrase()` interface.
- Export saved conversation transcripts and add user-customizable personal phrases.

## Screenshots

Add screenshots of the deployed or locally running UI here:

- `Home Page` — Landing page with 4-language hero preview and feature overview
- `Translator (Single & Two-Person Mode)` — Voice capture, Quick Phrases, suggestions, and conversation bubbles
- `Conversation History` — SQLite-backed translation log with delete/clear actions
- `Emergency Phrases` — Searchable 4-language emergency, travel, and food/shopping phrase cards
