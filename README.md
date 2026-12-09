# VoiceBridge – Breaking Language Barriers Through Voice

VoiceBridge is a Django web application designed to help two people who speak different languages communicate face-to-face using voice input, phrase translation, and audio playback. The initial MVP supports **Telugu ↔ English** and is structured so Hindi and other Indian languages can be added cleanly.

## Project Objectives

- Enable two-way voice-assisted communication between Telugu and English speakers.
- Use browser-native speech APIs for microphone speech capture and spoken output without paid third-party APIs.
- Provide an honest, offline Python phrasebook translator that never fabricates translations for unsupported sentences.
- Persist translation history locally using Django ORM and SQLite.
- Offer quick access to categorized emergency and travel phrases with voice playback.

## Features

- **Landing Page (`/`)**: Introduces VoiceBridge, its purpose, core features, and direct links to start translating or browse emergency phrases.
- **Voice Translator (`/translator/`)**:
  - Language selection (`Telugu` ↔ `English`) with one-click swap.
  - Browser microphone recording via the **Web Speech API** with permission error handling and graceful fallback for unsupported browsers.
  - Offline Python phrasebook lookup via a CSRF-protected Django JSON endpoint (`/api/translate/`).
  - Spoken output via the **SpeechSynthesis API** with Play and Stop controls.
- **Two-Person Conversation Mode**: Alternating `Person A` and `Person B` conversation bubbles that automatically flip translation direction after each turn.
- **Conversation History (`/history/`)**: Stores source language, target language, original text, translated text, speaker label, and timestamp in SQLite, with individual delete and clear-all actions.
- **Emergency Phrases (`/emergency/`)**: Categorized Telugu ↔ English phrases for Medical Emergencies, Asking for Directions, Railway Stations, Hotels, Transportation, and General Communication, each with English and Telugu audio playback buttons.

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
2. Choose **Single Mode** or **Two-Person Mode**, and select your source and target languages (for example, `English` → `Telugu`).
3. Click **Start Recording**, allow microphone permission when prompted, and speak a supported phrase (or type a phrase into the input box and click **Translate**).
4. View the translated text and click **Play Translated Voice** to hear it read aloud.
5. In **Two-Person Mode**, each translated message is added as a `Person A` or `Person B` bubble and the active language direction automatically flips for the reply.
6. Visit **History** to review, replay, delete individual entries, or clear all saved translations.
7. Visit **Emergency Phrases** to filter by situation and play English or Telugu phrases immediately.

## Browser Compatibility Limitations

- **Web Speech API (`SpeechRecognition`)**: Supported primarily in Chromium-based browsers (Chrome, Edge) over `localhost` or HTTPS. Firefox and some mobile browsers do not support `SpeechRecognition`; VoiceBridge displays a clear warning and allows typing phrases manually as a fallback.
- **SpeechSynthesis Voices**: English voices are available on most systems, while Telugu (`te-IN`) voice availability depends on the operating system and browser voice packs installed. If a dedicated voice is missing, VoiceBridge notifies the user clearly.

## Current Translation Limitations

- This MVP uses a **local offline Telugu ↔ English phrasebook** (`translator/translation.py`) rather than an external paid translation API.
- Only phrases included in the phrasebook (and normalized variants) are translated. Unsupported or arbitrary sentences return an explicit message instead of fake or guessed translations.

## Future Enhancements

- Add Hindi (`hi`) and additional Indian regional languages to `translator/translation.py`.
- Integrate an approved open-source or cloud translation provider behind the existing `translate_phrase()` interface.
- Export saved conversation transcripts and add user-customizable personal phrases.

## Screenshots

Add screenshots of the deployed or locally running UI here:

- `Home Page` — Landing page with hero preview and feature overview
- `Translator (Single & Two-Person Mode)` — Voice capture, phrasebook translation, and conversation bubbles
- `Conversation History` — SQLite-backed translation log with delete/clear actions
- `Emergency Phrases` — Categorized medical, travel, and general phrases with audio controls
