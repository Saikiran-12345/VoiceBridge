document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initTranslatorPage();
});

function initNavigation() {
    const navToggle = document.getElementById('nav-toggle');
    const primaryNav = document.getElementById('primary-nav');

    if (navToggle && primaryNav) {
        navToggle.addEventListener('click', () => {
            const isOpen = primaryNav.classList.toggle('is-open');
            navToggle.setAttribute('aria-expanded', String(isOpen));
        });
    }
}

function getLanguageMetadata() {
    const dataEl = document.getElementById('languages-data');
    if (!dataEl) return {};
    try {
        return JSON.parse(dataEl.textContent);
    } catch {
        return {};
    }
}

function getCsrfToken(container) {
    const input = container.querySelector('input[name="csrfmiddlewaretoken"]');
    return input ? input.value : '';
}

function initTranslatorPage() {
    const app = document.getElementById('translator-app');
    if (!app) return;

    const translateUrl = app.dataset.translateUrl;
    const languages = getLanguageMetadata();

    const sourceLangEl = document.getElementById('source-lang');
    const targetLangEl = document.getElementById('target-lang');
    const swapBtn = document.getElementById('swap-lang-btn');
    const startRecordBtn = document.getElementById('start-record-btn');
    const stopRecordBtn = document.getElementById('stop-record-btn');
    const statusPill = document.getElementById('recording-status');
    const browserWarning = document.getElementById('browser-warning');
    const sourceTextEl = document.getElementById('source-text');
    const translatedTextEl = document.getElementById('translated-text');
    const translateBtn = document.getElementById('translate-btn');
    const playVoiceBtn = document.getElementById('play-voice-btn');
    const stopVoiceBtn = document.getElementById('stop-voice-btn');
    const clearBtn = document.getElementById('clear-conversation-btn');
    const feedbackEl = document.getElementById('translation-feedback');

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    let recognition = null;
    let isRecording = false;

    function showWarning(message) {
        browserWarning.textContent = message;
        browserWarning.hidden = false;
    }

    function showFeedback(message, isError = false) {
        feedbackEl.textContent = message;
        feedbackEl.className = `feedback-message ${isError ? 'feedback-error' : 'feedback-success'}`;
        feedbackEl.hidden = false;
    }

    function clearFeedback() {
        feedbackEl.textContent = '';
        feedbackEl.hidden = true;
    }

    function setRecordingState(active, statusText) {
        isRecording = active;
        startRecordBtn.disabled = active || !SpeechRecognition;
        stopRecordBtn.disabled = !active;
        statusPill.textContent = statusText;
        statusPill.classList.toggle('is-recording', active);
    }

    if (!SpeechRecognition) {
        startRecordBtn.disabled = true;
        stopRecordBtn.disabled = true;
        statusPill.textContent = 'Voice input unavailable';
        showWarning(
            'Web Speech API is not supported in this browser. You can still type supported phrases below and use translation.'
        );
    }

    if (!('speechSynthesis' in window)) {
        playVoiceBtn.disabled = true;
        stopVoiceBtn.disabled = true;
    } else if (window.speechSynthesis.onvoiceschanged !== undefined) {
        window.speechSynthesis.onvoiceschanged = () => window.speechSynthesis.getVoices();
    }

    function swapLanguages() {
        const prevSource = sourceLangEl.value;
        sourceLangEl.value = targetLangEl.value;
        targetLangEl.value = prevSource;
        clearFeedback();
    }

    swapBtn.addEventListener('click', swapLanguages);

    sourceLangEl.addEventListener('change', () => {
        if (sourceLangEl.value === targetLangEl.value) {
            const other = Object.keys(languages).find((code) => code !== sourceLangEl.value);
            if (other) targetLangEl.value = other;
        }
    });

    targetLangEl.addEventListener('change', () => {
        if (targetLangEl.value === sourceLangEl.value) {
            const other = Object.keys(languages).find((code) => code !== targetLangEl.value);
            if (other) sourceLangEl.value = other;
        }
    });

    async function requestTranslation(text) {
        const trimmed = text.trim();
        if (!trimmed) {
            showFeedback('Please speak or enter a phrase before translating.', true);
            return null;
        }

        clearFeedback();
        translateBtn.disabled = true;

        try {
            const response = await fetch(translateUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCsrfToken(app),
                },
                body: JSON.stringify({
                    text: trimmed,
                    source_lang: sourceLangEl.value,
                    target_lang: targetLangEl.value,
                }),
            });

            const data = await response.json();
            if (!response.ok || !data.success) {
                translatedTextEl.value = '';
                showFeedback(data.error || 'Translation could not be completed.', true);
                return null;
            }

            translatedTextEl.value = data.translated_text;
            showFeedback('Phrase translated from local Telugu-English phrasebook.');
            return data;
        } catch {
            showFeedback('Unable to reach the Django translation server.', true);
            return null;
        } finally {
            translateBtn.disabled = false;
        }
    }

    function speakText(text, langCode) {
        if (!('speechSynthesis' in window)) {
            showFeedback('Text-to-Speech is not supported in this browser.', true);
            return;
        }

        const cleanText = text.trim();
        if (!cleanText) {
            showFeedback('Translate a phrase first before playing audio.', true);
            return;
        }

        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(cleanText);
        const speechCode = languages[langCode]?.speech_code || langCode;
        utterance.lang = speechCode;

        const voices = window.speechSynthesis.getVoices();
        const matchingVoice =
            voices.find((voice) => voice.lang.toLowerCase() === speechCode.toLowerCase()) ||
            voices.find((voice) => voice.lang.toLowerCase().startsWith(langCode.toLowerCase()));

        if (matchingVoice) {
            utterance.voice = matchingVoice;
        } else if (voices.length > 0) {
            showFeedback(
                `No dedicated ${languages[langCode]?.name || langCode} voice was found in your browser. Attempting default speech playback.`,
                true
            );
        }

        utterance.onerror = () => {
            showFeedback('Audio playback failed for this language in your browser.', true);
        };

        window.speechSynthesis.speak(utterance);
    }

    async function startRecording() {
        if (!SpeechRecognition || isRecording) return;

        clearFeedback();

        if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                stream.getTracks().forEach((track) => track.stop());
            } catch {
                setRecordingState(false, 'Microphone permission denied');
                showFeedback('Microphone access was denied. Allow microphone permission in your browser settings.', true);
                return;
            }
        }

        recognition = new SpeechRecognition();
        const sourceCode = sourceLangEl.value;
        recognition.lang = languages[sourceCode]?.speech_code || sourceCode;
        recognition.interimResults = false;
        recognition.maxAlternatives = 1;

        recognition.onstart = () => {
            setRecordingState(true, 'Listening...');
        };

        recognition.onresult = async (event) => {
            const transcript = event.results[0]?.[0]?.transcript || '';
            sourceTextEl.value = transcript;
            setRecordingState(false, 'Speech captured');
            if (transcript.trim()) {
                await requestTranslation(transcript);
            }
        };

        recognition.onerror = (event) => {
            const messages = {
                'not-allowed': 'Microphone permission was blocked by the browser.',
                'service-not-allowed': 'Speech recognition service is not allowed in this browser.',
                'no-speech': 'No speech was detected. Please try speaking again.',
                'audio-capture': 'No working microphone was detected.',
                network: 'Browser speech recognition requires a network connection to its speech service.',
            };
            const msg = messages[event.error] || `Speech recognition error: ${event.error}`;
            setRecordingState(false, 'Ready');
            showFeedback(msg, true);
        };

        recognition.onend = () => {
            if (isRecording) {
                setRecordingState(false, 'Ready');
            }
        };

        try {
            recognition.start();
        } catch {
            setRecordingState(false, 'Ready');
            showFeedback('Could not start speech recognition. Please try again.', true);
        }
    }

    function stopRecording() {
        if (recognition && isRecording) {
            recognition.stop();
        }
        setRecordingState(false, 'Stopped');
    }

    startRecordBtn.addEventListener('click', startRecording);
    stopRecordBtn.addEventListener('click', stopRecording);

    translateBtn.addEventListener('click', async () => {
        await requestTranslation(sourceTextEl.value);
    });

    playVoiceBtn.addEventListener('click', () => {
        speakText(translatedTextEl.value, targetLangEl.value);
    });

    stopVoiceBtn.addEventListener('click', () => {
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
        }
    });

    clearBtn.addEventListener('click', () => {
        sourceTextEl.value = '';
        translatedTextEl.value = '';
        clearFeedback();
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
        }
    });
}
