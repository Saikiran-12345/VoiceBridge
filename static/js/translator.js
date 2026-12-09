document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initSpeechButtons();
    initConfirmForms();
    initEmergencyFilters();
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

function readJsonScript(elementId, fallback) {
    const dataEl = document.getElementById(elementId);
    if (!dataEl) return fallback;
    try {
        return JSON.parse(dataEl.textContent);
    } catch {
        return fallback;
    }
}

function getCsrfToken(container) {
    const input = container.querySelector('input[name="csrfmiddlewaretoken"]');
    return input ? input.value : '';
}

function speakWithBrowser(text, langCode, languages, onStatus) {
    if (!('speechSynthesis' in window)) {
        if (onStatus) onStatus('Text-to-Speech is not supported in this browser.', true);
        return;
    }

    const cleanText = text.trim();
    if (!cleanText) {
        if (onStatus) onStatus('No translated text available to play.', true);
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
    } else if (voices.length > 0 && onStatus) {
        onStatus(
            `No dedicated ${languages[langCode]?.name || langCode} voice was found in your browser. Attempting default speech playback.`,
            true
        );
    }

    utterance.onerror = () => {
        if (onStatus) onStatus('Audio playback failed for this language in your browser.', true);
    };

    window.speechSynthesis.speak(utterance);
}

function initSpeechButtons() {
    const languages = readJsonScript('languages-data', {});
    const speechFeedback = document.getElementById('speech-feedback');

    if ('speechSynthesis' in window && window.speechSynthesis.onvoiceschanged !== undefined) {
        window.speechSynthesis.onvoiceschanged = () => window.speechSynthesis.getVoices();
    }

    function showSpeechStatus(msg, isError) {
        if (!speechFeedback) return;
        speechFeedback.textContent = msg;
        speechFeedback.className = `feedback-message ${isError ? 'feedback-error' : 'feedback-success'}`;
        speechFeedback.hidden = false;
    }

    document.addEventListener('click', (event) => {
        const speakBtn = event.target.closest('.js-speak-btn');
        if (speakBtn) {
            if (speechFeedback) speechFeedback.hidden = true;
            const text = speakBtn.dataset.text || '';
            const lang = speakBtn.dataset.lang || 'en';
            speakWithBrowser(text, lang, languages, showSpeechStatus);
            return;
        }

        const stopBtn = event.target.closest('.js-stop-speak-btn');
        if (stopBtn && 'speechSynthesis' in window) {
            window.speechSynthesis.cancel();
        }
    });
}

function initConfirmForms() {
    document.querySelectorAll('form[data-confirm]').forEach((form) => {
        form.addEventListener('submit', (event) => {
            const promptText = form.dataset.confirm || 'Are you sure?';
            if (!window.confirm(promptText)) {
                event.preventDefault();
            }
        });
    });
}

function initEmergencyFilters() {
    const tabs = document.querySelectorAll('.js-category-tab');
    const sections = document.querySelectorAll('[data-category-section]');
    const searchInput = document.getElementById('emergency-search');
    const emptyNotice = document.getElementById('emergency-empty-search');
    if (!tabs.length || !sections.length) return;

    let selectedCategory = 'all';

    function applyEmergencyFilters() {
        const query = (searchInput ? searchInput.value : '').trim().toLowerCase();
        let totalVisible = 0;

        sections.forEach((section) => {
            const matchesCategory = selectedCategory === 'all' || section.dataset.categorySection === selectedCategory;
            if (!matchesCategory) {
                section.hidden = true;
                return;
            }

            let sectionVisible = 0;
            section.querySelectorAll('.js-emergency-card').forEach((card) => {
                const haystack = card.dataset.searchText || '';
                const matchesSearch = !query || haystack.includes(query);
                card.hidden = !matchesSearch;
                if (matchesSearch) sectionVisible += 1;
            });

            section.hidden = sectionVisible === 0;
            totalVisible += sectionVisible;
        });

        if (emptyNotice) {
            emptyNotice.hidden = totalVisible > 0;
        }
    }

    tabs.forEach((tab) => {
        tab.addEventListener('click', () => {
            selectedCategory = tab.dataset.category || 'all';
            tabs.forEach((btn) => {
                const isActive = btn === tab;
                btn.setAttribute('aria-pressed', String(isActive));
                btn.classList.toggle('btn-primary', isActive);
                btn.classList.toggle('btn-secondary', !isActive);
            });
            applyEmergencyFilters();
        });
    });

    if (searchInput) {
        searchInput.addEventListener('input', applyEmergencyFilters);
    }
}

function initTranslatorPage() {
    const app = document.getElementById('translator-app');
    if (!app) return;

    const translateUrl = app.dataset.translateUrl;
    const languages = readJsonScript('languages-data', {});
    const phraseEntries = readJsonScript('phrase-entries-data', []);

    const modeSingleBtn = document.getElementById('mode-single-btn');
    const modeConvBtn = document.getElementById('mode-conversation-btn');
    const speakerBanner = document.getElementById('speaker-banner');
    const activeSpeakerLabel = document.getElementById('active-speaker-label');
    const switchSpeakerBtn = document.getElementById('switch-speaker-btn');

    const sourceLangEl = document.getElementById('source-lang');
    const targetLangEl = document.getElementById('target-lang');
    const swapBtn = document.getElementById('swap-lang-btn');
    const startRecordBtn = document.getElementById('start-record-btn');
    const stopRecordBtn = document.getElementById('stop-record-btn');
    const statusPill = document.getElementById('recording-status');
    const autoSpeakToggle = document.getElementById('auto-speak-toggle');
    const browserWarning = document.getElementById('browser-warning');
    const sourceTextEl = document.getElementById('source-text');
    const translatedTextEl = document.getElementById('translated-text');
    const translateBtn = document.getElementById('translate-btn');
    const playVoiceBtn = document.getElementById('play-voice-btn');
    const stopVoiceBtn = document.getElementById('stop-voice-btn');
    const copyBtn = document.getElementById('copy-translation-btn');
    const clearBtn = document.getElementById('clear-conversation-btn');
    const feedbackEl = document.getElementById('translation-feedback');
    const suggestionBox = document.getElementById('suggestion-box');

    const feedEl = document.getElementById('conversation-feed');
    const emptyStateEl = document.getElementById('conversation-empty');
    const countEl = document.getElementById('conversation-count');

    const quickListEl = document.getElementById('quick-phrases-list');
    const quickSearchEl = document.getElementById('quick-phrase-search');
    const quickCatButtons = document.querySelectorAll('.js-quick-cat-btn');

    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    let recognition = null;
    let isRecording = false;
    let isConversationMode = false;
    let activeSpeaker = 'A';
    let messageCount = 0;
    let lastTranslatedLang = targetLangEl.value;
    let selectedQuickCategory = 'all';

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
        if (suggestionBox) {
            suggestionBox.innerHTML = '';
            suggestionBox.hidden = true;
        }
    }

    function renderSuggestions(suggestions) {
        if (!suggestionBox || !Array.isArray(suggestions) || suggestions.length === 0) {
            return;
        }
        suggestionBox.innerHTML = '';

        const label = document.createElement('span');
        label.className = 'suggestion-label';
        label.textContent = 'Did you mean:';
        suggestionBox.appendChild(label);

        suggestions.forEach((phrase) => {
            const chip = document.createElement('button');
            chip.type = 'button';
            chip.className = 'btn btn-sm btn-secondary phrase-chip';
            chip.textContent = phrase;
            chip.addEventListener('click', async () => {
                sourceTextEl.value = phrase;
                await requestTranslation(phrase);
            });
            suggestionBox.appendChild(chip);
        });

        suggestionBox.hidden = false;
    }

    function renderQuickPhrases() {
        if (!quickListEl) return;
        const srcLang = sourceLangEl.value;
        const tgtLang = targetLangEl.value;
        const query = (quickSearchEl ? quickSearchEl.value : '').trim().toLowerCase();

        const filtered = phraseEntries.filter((entry) => {
            const matchesCat = selectedQuickCategory === 'all' || entry.category === selectedQuickCategory;
            if (!matchesCat) return false;
            if (!query) return true;
            return Object.values(entry).some((val) => String(val).toLowerCase().includes(query));
        });

        quickListEl.innerHTML = '';

        if (filtered.length === 0) {
            const empty = document.createElement('p');
            empty.className = 'empty-state';
            empty.textContent = 'No quick phrases match your search.';
            quickListEl.appendChild(empty);
            return;
        }

        filtered.forEach((entry) => {
            const sourcePhrase = entry[srcLang] || entry.en;
            const targetHint = entry[tgtLang] || '';
            const btn = document.createElement('button');
            btn.type = 'button';
            btn.className = 'phrase-chip-card';
            btn.title = targetHint ? `Translates to: ${targetHint}` : sourcePhrase;

            const mainSpan = document.createElement('span');
            mainSpan.className = 'phrase-chip-main';
            mainSpan.textContent = sourcePhrase;

            const subSpan = document.createElement('span');
            subSpan.className = 'phrase-chip-sub';
            subSpan.textContent = targetHint;

            btn.appendChild(mainSpan);
            btn.appendChild(subSpan);
            btn.addEventListener('click', async () => {
                sourceTextEl.value = sourcePhrase;
                await requestTranslation(sourcePhrase);
            });
            quickListEl.appendChild(btn);
        });
    }

    function setRecordingState(active, statusText) {
        isRecording = active;
        startRecordBtn.disabled = active || !SpeechRecognition;
        stopRecordBtn.disabled = !active;
        statusPill.textContent = statusText;
        statusPill.classList.toggle('is-recording', active);
    }

    function updateSpeakerUI() {
        if (!isConversationMode) {
            speakerBanner.hidden = true;
            return;
        }
        speakerBanner.hidden = false;
        const srcName = languages[sourceLangEl.value]?.name || sourceLangEl.value;
        const tgtName = languages[targetLangEl.value]?.name || targetLangEl.value;
        activeSpeakerLabel.textContent = `Active Speaker: Person ${activeSpeaker} (${srcName} → ${tgtName})`;
    }

    function setMode(conversationEnabled) {
        isConversationMode = conversationEnabled;
        modeSingleBtn.setAttribute('aria-pressed', String(!conversationEnabled));
        modeConvBtn.setAttribute('aria-pressed', String(conversationEnabled));
        modeSingleBtn.classList.toggle('btn-primary', !conversationEnabled);
        modeSingleBtn.classList.toggle('btn-secondary', conversationEnabled);
        modeConvBtn.classList.toggle('btn-primary', conversationEnabled);
        modeConvBtn.classList.toggle('btn-secondary', !conversationEnabled);
        updateSpeakerUI();
    }

    modeSingleBtn.addEventListener('click', () => setMode(false));
    modeConvBtn.addEventListener('click', () => setMode(true));

    if (!SpeechRecognition) {
        startRecordBtn.disabled = true;
        stopRecordBtn.disabled = true;
        statusPill.textContent = 'Voice input unavailable';
        showWarning(
            'Web Speech API is not supported in this browser. You can still type supported phrases or tap any Quick Phrase below.'
        );
    }

    if (!('speechSynthesis' in window)) {
        playVoiceBtn.disabled = true;
        stopVoiceBtn.disabled = true;
        if (autoSpeakToggle) autoSpeakToggle.disabled = true;
    }

    function swapLanguages() {
        const prevSource = sourceLangEl.value;
        sourceLangEl.value = targetLangEl.value;
        targetLangEl.value = prevSource;
        updateSpeakerUI();
        renderQuickPhrases();
    }

    function switchSpeakerTurn() {
        activeSpeaker = activeSpeaker === 'A' ? 'B' : 'A';
        swapLanguages();
    }

    swapBtn.addEventListener('click', () => {
        swapLanguages();
        clearFeedback();
    });

    switchSpeakerBtn.addEventListener('click', () => {
        switchSpeakerTurn();
        clearFeedback();
    });

    sourceLangEl.addEventListener('change', () => {
        if (sourceLangEl.value === targetLangEl.value) {
            const other = Object.keys(languages).find((code) => code !== sourceLangEl.value);
            if (other) targetLangEl.value = other;
        }
        updateSpeakerUI();
        renderQuickPhrases();
    });

    targetLangEl.addEventListener('change', () => {
        if (targetLangEl.value === sourceLangEl.value) {
            const other = Object.keys(languages).find((code) => code !== targetLangEl.value);
            if (other) sourceLangEl.value = other;
        }
        updateSpeakerUI();
        renderQuickPhrases();
    });

    quickCatButtons.forEach((btn) => {
        btn.addEventListener('click', () => {
            selectedQuickCategory = btn.dataset.category || 'all';
            quickCatButtons.forEach((item) => {
                const isActive = item === btn;
                item.setAttribute('aria-pressed', String(isActive));
                item.classList.toggle('btn-primary', isActive);
                item.classList.toggle('btn-secondary', !isActive);
            });
            renderQuickPhrases();
        });
    });

    if (quickSearchEl) {
        quickSearchEl.addEventListener('input', renderQuickPhrases);
    }

    function appendConversationBubble(data, speakerUsed) {
        if (emptyStateEl) {
            emptyStateEl.hidden = true;
        }

        messageCount += 1;
        countEl.textContent = `${messageCount} ${messageCount === 1 ? 'message' : 'messages'}`;

        const bubble = document.createElement('article');
        const isPersonB = isConversationMode && speakerUsed === 'B';
        bubble.className = `bubble ${isPersonB ? 'bubble-b' : 'bubble-a'}`;

        const srcName = languages[data.source_lang]?.name || data.source_lang;
        const tgtName = languages[data.target_lang]?.name || data.target_lang;

        const headerRow = document.createElement('div');
        headerRow.className = 'bubble-header';

        const label = document.createElement('span');
        label.className = 'bubble-label';
        label.textContent = `${data.speaker} · ${srcName} → ${tgtName}`;

        const playBtn = document.createElement('button');
        playBtn.type = 'button';
        playBtn.className = 'btn btn-sm btn-secondary js-speak-btn';
        playBtn.dataset.text = data.translated_text;
        playBtn.dataset.lang = data.target_lang;
        playBtn.textContent = 'Play';

        headerRow.appendChild(label);
        headerRow.appendChild(playBtn);

        const srcPara = document.createElement('p');
        srcPara.className = 'bubble-source';
        srcPara.textContent = data.source_text;

        const tgtPara = document.createElement('p');
        tgtPara.className = 'bubble-target';
        tgtPara.textContent = data.translated_text;

        bubble.appendChild(headerRow);
        bubble.appendChild(srcPara);
        bubble.appendChild(tgtPara);
        feedEl.appendChild(bubble);
    }

    async function requestTranslation(text) {
        const trimmed = text.trim();
        if (!trimmed) {
            showFeedback('Please speak or enter a phrase before translating.', true);
            return null;
        }

        clearFeedback();
        translateBtn.disabled = true;

        const speakerUsed = activeSpeaker;
        const speakerLabel = isConversationMode ? `Person ${speakerUsed}` : 'Single Mode';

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
                    speaker: speakerLabel,
                }),
            });

            const data = await response.json();
            if (!response.ok || !data.success) {
                translatedTextEl.value = '';
                showFeedback(data.error || 'Translation could not be completed.', true);
                renderSuggestions(data.suggestions);
                return null;
            }

            translatedTextEl.value = data.translated_text;
            lastTranslatedLang = data.target_lang;
            appendConversationBubble(data, speakerUsed);

            const engineLabel =
                data.translation_source === 'online' ? 'online translator' : 'offline phrasebook';

            if (isConversationMode) {
                switchSpeakerTurn();
                showFeedback(
                    `Translated via ${engineLabel} for Person ${speakerUsed} and saved to history. Ready for Person ${activeSpeaker} to reply.`
                );
            } else {
                showFeedback(`Translated via ${engineLabel} and saved to history.`);
            }

            if (autoSpeakToggle && autoSpeakToggle.checked) {
                speakWithBrowser(data.translated_text, data.target_lang, languages, showFeedback);
            }

            return data;
        } catch {
            showFeedback('Unable to reach the Django translation server.', true);
            return null;
        } finally {
            translateBtn.disabled = false;
        }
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
        speakWithBrowser(translatedTextEl.value, lastTranslatedLang || targetLangEl.value, languages, showFeedback);
    });

    stopVoiceBtn.addEventListener('click', () => {
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
        }
    });

    if (copyBtn) {
        copyBtn.addEventListener('click', async () => {
            const text = translatedTextEl.value.trim();
            if (!text) {
                showFeedback('Translate a phrase first before copying.', true);
                return;
            }
            if (!navigator.clipboard || !navigator.clipboard.writeText) {
                showFeedback('Clipboard copy is unavailable in this browser.', true);
                return;
            }
            try {
                await navigator.clipboard.writeText(text);
                showFeedback('Translated text copied to clipboard.');
            } catch {
                showFeedback('Could not copy text to clipboard.', true);
            }
        });
    }

    clearBtn.addEventListener('click', () => {
        sourceTextEl.value = '';
        translatedTextEl.value = '';
        clearFeedback();
        if ('speechSynthesis' in window) {
            window.speechSynthesis.cancel();
        }
        feedEl.querySelectorAll('.bubble').forEach((node) => node.remove());
        if (emptyStateEl) {
            emptyStateEl.hidden = false;
        }
        messageCount = 0;
        countEl.textContent = '0 messages';
        activeSpeaker = 'A';
        lastTranslatedLang = targetLangEl.value;
        updateSpeakerUI();
    });

    renderQuickPhrases();
}
