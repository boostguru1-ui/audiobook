
// ======================================
// Globale Variablen für Status
// ======================================
let currentAudioJobId = null;
let audioStatusInterval = null;
let currentManuscriptJobId = null;
let manuscriptStatusInterval = null;
let currentSubchapterJobId = null;
let subchapterStatusInterval = null;
let currentSentenceChunkingJobId = null;
let sentenceChunkingStatusInterval = null;
let currentTtsFormattingJobId = null;
let ttsFormattingStatusInterval = null;

let selectedSegmentFilePath = null; // Für den Text-Editor
let selectedSegmentElement = null; // Um das ausgewählte Element zu markieren
let availableAudioChunks = []; // Speichert die Liste der gescannten Chunks für die Auswahl

// ======================================
// Helper Funktionen
// ======================================
function showMessage(targetId, msg, type = 'info') {
    const statusDiv = document.getElementById(targetId);
    const errorDiv = document.getElementById(targetId.replace('Status', 'ErrorMessage'));
    statusDiv.innerHTML = `<span class="status-message ${type}">${msg}</span>`;
    if (errorDiv) {
        if (type === 'error') {
            errorDiv.innerHTML = msg;
        } else {
            errorDiv.innerHTML = '';
        }
    }
}

function updateProgressBar(progressBarId, progress, currentInfoId, currentItem, currentCount, totalCount) {
    const progressBar = document.getElementById(progressBarId);
    const currentInfo = document.getElementById(currentInfoId);
    
    progressBar.style.width = `${progress}%`;
    progressBar.innerText = `${progress}%`;
    if (currentInfo) {
        let infoText = ``;
        if (currentItem) {
            infoText += `Verarbeite: ${currentItem} `;
        }
        if (totalCount > 0) {
            infoText += `(${currentCount || 0} / ${totalCount || 0})`;
        }
        currentInfo.innerText = infoText.trim();
    }
}

// ======================================
// Manuskript Verarbeitung (DOCX zu Kapiteln)
// ======================================
async function scanManuscriptFolder() {
    const inputFolder = document.getElementById('manuscriptInputFolder').value;
    showMessage('manuscriptStatus', 'Scanne Ordner nach .docx Dateien...', 'info');
    const fileListContainer = document.getElementById('manuscriptFileListContainer');
    fileListContainer.style.display = 'block';
    fileListContainer.innerHTML = 'Lade Dateien...';

    try {
        const response = await fetch('/api/scan_docx', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ directory: inputFolder })
        });
        const data = await response.json();

        if (response.ok) {
            fileListContainer.innerHTML = '<strong>Gefundene DOCX Dateien:</strong><br>';
            if (data.files.length > 0) {
                data.files.forEach(file => {
                    fileListContainer.innerHTML += `<div class="file-item" onclick="selectManuscriptFile('${file.path}')">${file.name} (${file.size})</div>`;
                });
                showMessage('manuscriptStatus', `Ordner erfolgreich gescannt. ${data.files.length} DOCX Dateien gefunden.`, 'success');
            } else {
                fileListContainer.innerHTML += `<div>Keine .docx Dateien im Ordner gefunden.</div>`;
                showMessage('manuscriptStatus', `Keine .docx Dateien im Ordner gefunden.`, 'warning');
            }
        } else {
            showMessage('manuscriptStatus', `Fehler beim Scannen: ${data.error}`, 'error');
            fileListContainer.innerHTML = `Fehler: ${data.error}`;
        }
    } catch (error) {
        showMessage('manuscriptStatus', `Netzwerkfehler beim Scannen: ${error}`, 'error');
        fileListContainer.innerHTML = `Netzwerkfehler: ${error}`;
    }
}

function selectManuscriptFile(filePath) {
    document.getElementById('manuscriptOutputFile').value = filePath;
    const items = document.querySelectorAll('#manuscriptFileListContainer .file-item');
    items.forEach(item => {
        if (item.getAttribute('onclick').includes(filePath)) { 
            item.classList.add('selected');
        } else {
            item.classList.remove('selected');
        }
    });
}

async function startManuscriptProcessing() {
    const inputDocxPath = document.getElementById('manuscriptOutputFile').value;
    const outputFolder = document.getElementById('chaptersOutputFolder').value;

    if (!inputDocxPath) {
        showMessage('manuscriptStatus', 'Bitte wählen Sie eine .docx Datei aus.', 'warning');
        return;
    }

    showMessage('manuscriptStatus', 'Manuskriptverarbeitung wird gestartet...', 'info');
    updateProgressBar('manuscriptProgressBar', 0, 'manuscriptCurrentItemInfo', '', 0, 0);

    try {
        const response = await fetch('/api/start_manuscript_processing', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                input_docx_path: inputDocxPath,
                output_folder: outputFolder
            })
        });
        const data = await response.json();

        if (response.ok && data.status === 'success') {
            currentManuscriptJobId = data.job_id;
            showMessage('manuscriptStatus', `Manuskriptverarbeitung gestartet. Job-ID: ${currentManuscriptJobId}`, 'info');
            if (manuscriptStatusInterval) clearInterval(manuscriptStatusInterval);
            manuscriptStatusInterval = setInterval(getManuscriptProcessingStatus, 1000);
        } else {
            showMessage('manuscriptStatus', `Fehler beim Starten der Verarbeitung: ${data.message}`, 'error');
        }
    } catch (error) {
        showMessage('manuscriptStatus', `Netzwerkfehler beim Starten der Verarbeitung: ${error}`, 'error');
    }
}

async function getManuscriptProcessingStatus() {
    if (!currentManuscriptJobId) return;

    try {
        const response = await fetch(`/api/get_manuscript_status/${currentManuscriptJobId}`);
        const data = await response.json();

        if (response.ok && data.status) {
            showMessage('manuscriptStatus', data.message, data.status_type);
            updateProgressBar('manuscriptProgressBar', data.progress, 'manuscriptCurrentItemInfo', data.current_item, data.current || 0, data.total_items || 0);
            
            if (data.status === 'complete' || data.status === 'error' || data.status === 'warning') {
                clearInterval(manuscriptStatusInterval);
                manuscriptStatusInterval = null;
                currentManuscriptJobId = null;
                if (data.status === 'complete') {
                     showMessage('manuscriptStatus', `Verarbeitung abgeschlossen. Output: ${data.output_path || 'N/A'}`, 'success');
                     listSegments(); // Segmente im Editor neu laden
                     document.getElementById('subchapterInputFolder').value = data.output_path; // Nächsten Input aktualisieren
                }
            }
        } else {
            showMessage('manuscriptStatus', `Fehler beim Abrufen des Status: ${data.message}`, 'error');
            clearInterval(manuscriptStatusInterval);
            manuscriptStatusInterval = null;
            currentManuscriptJobId = null;
        }
    } catch (error) {
        showMessage('manuscriptStatus', `Netzwerkfehler beim Status-Update: ${error}`, 'error');
        clearInterval(manuscriptStatusInterval);
        manuscriptStatusInterval = null;
        currentManuscriptJobId = null;
    }
}

function clearManuscriptStatus() {
    clearInterval(manuscriptStatusInterval);
    manuscriptStatusInterval = null;
    currentManuscriptJobId = null;
    document.getElementById('manuscriptStatus').innerText = 'Bereit.';
    document.getElementById('manuscriptProgressBar').style.width = '0%';
    document.getElementById('manuscriptProgressBar').innerText = '0%';
    document.getElementById('manuscriptCurrentItemInfo').innerText = '';
    document.getElementById('manuscriptErrorMessage').innerText = '';
    document.getElementById('manuscriptFileListContainer').style.display = 'none';
    document.getElementById('manuscriptOutputFile').value = '';
}

// ======================================
// Unterkapitel Aufteilung
// ======================================
async function scanSubchapterInputFolder() {
    const inputFolder = document.getElementById('subchapterInputFolder').value;
    showMessage('subchapterStatus', 'Scanne Ordner nach Kapiteltexten...', 'info');
    const fileListContainer = document.getElementById('subchapterInputFileListContainer');
    fileListContainer.style.display = 'block';
    fileListContainer.innerHTML = 'Lade Dateien...';

    try {
        const response = await fetch('/api/scan', { // Wiederverwendung der /api/scan Route
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ directory: inputFolder })
        });
        const data = await response.json();

        if (response.ok) {
            fileListContainer.innerHTML = '<strong>Gefundene Kapitel-TXT Dateien:</strong><br>';
            if (data.files.length > 0) {
                data.files.forEach(file => {
                    fileListContainer.innerHTML += `<div class="file-item">${file.name} (${file.size})</div>`;
                });
                showMessage('subchapterStatus', `Ordner erfolgreich gescannt. ${data.files.length} Kapiteldateien gefunden.`, 'success');
            } else {
                fileListContainer.innerHTML += `<div>Keine .txt Dateien im Ordner gefunden.</div>`;
                showMessage('subchapterStatus', `Keine .txt Dateien im Ordner gefunden.`, 'warning');
            }
        } else {
            showMessage('subchapterStatus', `Fehler beim Scannen: ${data.error}`, 'error');
            fileListContainer.innerHTML = `Fehler: ${data.error}`;
        }
    } catch (error) {
        showMessage('subchapterStatus', `Netzwerkfehler beim Scannen: ${error}`, 'error');
        fileListContainer.innerHTML = `Netzwerkfehler: ${error}`;
    }
}

async function startSubchapterSplitting() {
    const inputFolder = document.getElementById('subchapterInputFolder').value;
    const outputFolder = document.getElementById('subchaptersOutputFolder').value;

    showMessage('subchapterStatus', 'Unterkapitel-Aufteilung wird gestartet...', 'info');
    updateProgressBar('subchapterProgressBar', 0, 'subchapterCurrentItemInfo', '', 0, 0);

    try {
        const response = await fetch('/api/start_subchapter_splitting', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                input_folder: inputFolder,
                output_folder: outputFolder
            })
        });
        const data = await response.json();

        if (response.ok && data.status === 'success') {
            currentSubchapterJobId = data.job_id;
            showMessage('subchapterStatus', `Unterkapitel-Aufteilung gestartet. Job-ID: ${currentSubchapterJobId}`, 'info');
            if (subchapterStatusInterval) clearInterval(subchapterStatusInterval);
            subchapterStatusInterval = setInterval(getSubchapterSplittingStatus, 1000);
        } else {
            showMessage('subchapterStatus', `Fehler beim Starten der Aufteilung: ${data.message}`, 'error');
        }
    } catch (error) {
        showMessage('subchapterStatus', `Netzwerkfehler beim Starten der Aufteilung: ${error}`, 'error');
    }
}

async function getSubchapterSplittingStatus() {
    if (!currentSubchapterJobId) return;

    try {
        const response = await fetch(`/api/get_subchapter_status/${currentSubchapterJobId}`);
        const data = await response.json();

        if (response.ok && data.status) {
            showMessage('subchapterStatus', data.message, data.status_type);
            updateProgressBar('subchapterProgressBar', data.progress, 'subchapterCurrentItemInfo', data.current_item, data.current || 0, data.total_items || 0);
            
            if (data.status === 'complete' || data.status === 'error' || data.status === 'warning') {
                clearInterval(subchapterStatusInterval);
                subchapterStatusInterval = null;
                currentSubchapterJobId = null;
                if (data.status === 'complete') {
                     showMessage('subchapterStatus', `Aufteilung abgeschlossen. Output: ${data.output_path || 'N/A'}`, 'success');
                     document.getElementById('sentenceChunkingInputFolder').value = data.output_path; // Nächsten Input aktualisieren
                }
            }
        } else {
            showMessage('subchapterStatus', `Fehler beim Abrufen des Status: ${data.message}`, 'error');
            clearInterval(subchapterStatusInterval);
            subchapterStatusInterval = null;
            currentSubchapterJobId = null;
        }
    } catch (error) {
        showMessage('subchapterStatus', `Netzwerkfehler beim Status-Update: ${error}`, 'error');
        clearInterval(subchapterStatusInterval);
        subchapterStatusInterval = null;
        currentSubchapterJobId = null;
    }
}

// ======================================
// Satz-Chunking
// ======================================
async function scanSentenceChunkingInputFolder() {
    const inputFolder = document.getElementById('sentenceChunkingInputFolder').value;
    showMessage('sentenceChunkingStatus', 'Scanne Ordner nach Texten für Satz-Chunking...', 'info');
    const fileListContainer = document.getElementById('sentenceChunkingInputFileListContainer');
    fileListContainer.style.display = 'block';
    fileListContainer.innerHTML = 'Lade Dateien...';

    try {
        const response = await fetch('/api/scan', { // Wiederverwendung der /api/scan Route
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ directory: inputFolder })
        });
        const data = await response.json();

        if (response.ok) {
            fileListContainer.innerHTML = '<strong>Gefundene TXT Dateien:</strong><br>';
            if (data.files.length > 0) {
                data.files.forEach(file => {
                    fileListContainer.innerHTML += `<div class="file-item">${file.name} (${file.size})</div>`;
                });
                showMessage('sentenceChunkingStatus', `Ordner erfolgreich gescannt. ${data.files.length} Dateien gefunden.`, 'success');
            } else {
                fileListContainer.innerHTML += `<div>Keine .txt Dateien im Ordner gefunden.</div>`;
                showMessage('sentenceChunkingStatus', `Keine .txt Dateien im Ordner gefunden.`, 'warning');
            }
        } else {
            showMessage('sentenceChunkingStatus', `Fehler beim Scannen: ${data.error}`, 'error');
            fileListContainer.innerHTML = `Fehler: ${data.error}`;
        }
    } catch (error) {
        showMessage('sentenceChunkingStatus', `Netzwerkfehler beim Scannen: ${error}`, 'error');
        fileListContainer.innerHTML = `Netzwerkfehler: ${error}`;
    }
}

async function startSentenceChunking() {
    const inputFolder = document.getElementById('sentenceChunkingInputFolder').value;
    const outputFolder = document.getElementById('sentenceChunkingOutputFolder').value;
    const sentencesPerChunk = parseInt(document.getElementById('sentencesPerChunk').value);

    showMessage('sentenceChunkingStatus', 'Satz-Chunking wird gestartet...', 'info');
    updateProgressBar('sentenceChunkingProgressBar', 0, 'sentenceChunkingCurrentItemInfo', '', 0, 0);

    try {
        const response = await fetch('/api/start_sentence_chunking', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                input_folder: inputFolder,
                output_folder: outputFolder,
                sentences_per_chunk: sentencesPerChunk
            })
        });
        const data = await response.json();

        if (response.ok && data.status === 'success') {
            currentSentenceChunkingJobId = data.job_id;
            showMessage('sentenceChunkingStatus', `Satz-Chunking gestartet. Job-ID: ${currentSentenceChunkingJobId}`, 'info');
            if (sentenceChunkingStatusInterval) clearInterval(sentenceChunkingStatusInterval);
            sentenceChunkingStatusInterval = setInterval(getSentenceChunkingStatus, 1000);
        } else {
            showMessage('sentenceChunkingStatus', `Fehler beim Starten des Chunking: ${data.message}`, 'error');
        }
    } catch (error) {
        showMessage('sentenceChunkingStatus', `Netzwerkfehler beim Starten des Chunking: ${error}`, 'error');
    }
}

async function getSentenceChunkingStatus() {
    if (!currentSentenceChunkingJobId) return;

    try {
        const response = await fetch(`/api/get_sentence_chunking_status/${currentSentenceChunkingJobId}`);
        const data = await response.json();

        if (response.ok && data.status) {
            showMessage('sentenceChunkingStatus', data.message, data.status_type);
            updateProgressBar('sentenceChunkingProgressBar', data.progress, 'sentenceChunkingCurrentItemInfo', data.current_item, data.current || 0, data.total_items || 0);
            
            if (data.status === 'complete' || data.status === 'error' || data.status === 'warning') {
                clearInterval(sentenceChunkingStatusInterval);
                sentenceChunkingStatusInterval = null;
                currentSentenceChunkingJobId = null;
                if (data.status === 'complete') {
                             showMessage('sentenceChunkingStatus', `Satz-Chunking abgeschlossen. Output: ${data.output_path || 'N/A'}`, 'success');
                             document.getElementById('ttsFormatInputFolder').value = data.output_path; // Nächsten Input aktualisieren
                        }
                    }
                } else {
                    showMessage('sentenceChunkingStatus', `Fehler beim Abrufen des Status: ${data.message}`, 'error');
                    clearInterval(sentenceChunkingStatusInterval);
                    sentenceChunkingStatusInterval = null;
                    currentSentenceChunkingJobId = null;
                }
            } catch (error) {
                showMessage('sentenceChunkingStatus', `Netzwerkfehler beim Status-Update: ${error}`, 'error');
                clearInterval(sentenceChunkingStatusInterval);
                sentenceChunkingStatusInterval = null;
                currentSentenceChunkingJobId = null;
            }
        }

        // ======================================
        // TTS Formatierung
        // ======================================
        async function scanTtsFormatInputFolder() {
            const inputFolder = document.getElementById('ttsFormatInputFolder').value;
            showMessage('ttsFormattingStatus', 'Scanne Ordner nach Chunks für TTS-Formatierung...', 'info');
            const fileListContainer = document.getElementById('ttsFormatInputFileListContainer');
            fileListContainer.style.display = 'block';
            fileListContainer.innerHTML = 'Lade Dateien...';

            try {
                const response = await fetch('/api/scan', { // Wiederverwendung der /api/scan Route
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ directory: inputFolder })
                });
                const data = await response.json();

                if (response.ok) {
                    fileListContainer.innerHTML = '<strong>Gefundene TXT Chunks:</strong><br>';
                    if (data.files.length > 0) {
                        data.files.forEach(file => {
                            fileListContainer.innerHTML += `<div class="file-item">${file.name} (${file.size})</div>`;
                        });
                        showMessage('ttsFormattingStatus', `Ordner erfolgreich gescannt. ${data.files.length} Chunks gefunden.`, 'success');
                    } else {
                        fileListContainer.innerHTML += `<div>Keine .txt Dateien im Ordner gefunden.</div>`;
                        showMessage('ttsFormattingStatus', `Keine .txt Dateien im Ordner gefunden.`, 'warning');
                    }
                } else {
                    showMessage('ttsFormattingStatus', `Fehler beim Scannen: ${data.error}`, 'error');
                    fileListContainer.innerHTML = `Fehler: ${data.error}`;
                }
            } catch (error) {
                showMessage('ttsFormattingStatus', `Netzwerkfehler beim Scannen: ${error}`, 'error');
                fileListContainer.innerHTML = `Netzwerkfehler: ${error}`;
            }
        }

        async function startTtsFormatting() {
            const inputFolder = document.getElementById('ttsFormatInputFolder').value;
            const outputFolder = document.getElementById('ttsFormatOutputFolder').value;

            showMessage('ttsFormattingStatus', 'TTS-Formatierung wird gestartet...', 'info');
            updateProgressBar('ttsFormattingProgressBar', 0, 'ttsFormattingCurrentItemInfo', '', 0, 0);

            try {
                const response = await fetch('/api/start_tts_formatting', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        input_folder: inputFolder,
                        output_folder: outputFolder
                    })
                });
                const data = await response.json();

                if (response.ok && data.status === 'success') {
                    currentTtsFormattingJobId = data.job_id;
                    showMessage('ttsFormattingStatus', `TTS-Formatierung gestartet. Job-ID: ${currentTtsFormattingJobId}`, 'info');
                    if (ttsFormattingStatusInterval) clearInterval(ttsFormattingStatusInterval);
                    ttsFormattingStatusInterval = setInterval(getTtsFormattingStatus, 1000);
                } else {
                    showMessage('ttsFormattingStatus', `Fehler beim Starten der Formatierung: ${data.message}`, 'error');
                }
            } catch (error) {
                showMessage('ttsFormattingStatus', `Netzwerkfehler beim Starten der Formatierung: ${error}`, 'error');
            }
        }

        async function getTtsFormattingStatus() {
            if (!currentTtsFormattingJobId) return;

            try {
                const response = await fetch(`/api/get_tts_formatting_status/${currentTtsFormattingJobId}`);
                const data = await response.json();

                if (response.ok && data.status) {
                    showMessage('ttsFormattingStatus', data.message, data.status_type);
                    updateProgressBar('ttsFormattingProgressBar', data.progress, 'ttsFormattingCurrentItemInfo', data.current_item, data.current || 0, data.total_items || 0);
                    
                    if (data.status === 'complete' || data.status === 'error' || data.status === 'warning') {
                        clearInterval(ttsFormattingStatusInterval);
                        ttsFormattingStatusInterval = null;
                        currentTtsFormattingJobId = null;
                        if (data.status === 'complete') {
                             showMessage('ttsFormattingStatus', `Formatierung abgeschlossen. Output: ${data.output_path || 'N/A'}`, 'success');
                             document.getElementById('inputFolder').value = data.output_path; // Audio-Input aktualisieren
                             scanAudioInputFolder(); // Audio-Chunks für Generierung scannen
                        }
                    }
                } else {
                    showMessage('ttsFormattingStatus', `Fehler beim Abrufen des Status: ${data.message}`, 'error');
                    clearInterval(ttsFormattingStatusInterval);
                    ttsFormattingStatusInterval = null;
                    currentTtsFormattingJobId = null;
                }
            } catch (error) {
                showMessage('ttsFormattingStatus', `Netzwerkfehler beim Status-Update: ${error}`, 'error');
                clearInterval(ttsFormattingStatusInterval);
                ttsFormattingStatusInterval = null;
                currentTtsFormattingJobId = null;
            }
        }

        // ======================================
        // Text Segment Editor
        // ======================================
        async function listSegments() {
            const segmentsFolder = document.getElementById('segmentsFolder').value;
            const segmentListContainer = document.getElementById('segmentListContainer');
            segmentListContainer.innerHTML = 'Lade Segmente...';
            document.getElementById('segmentEditorMessage').innerHTML = '';

            try {
                const response = await fetch('/api/list_text_segments', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ directory: segmentsFolder })
                });
                const data = await response.json();

                if (response.ok) {
                    segmentListContainer.innerHTML = '';
                    if (data.files.length > 0) {
                        data.files.forEach(file => {
                            segmentListContainer.innerHTML += `<div class="file-item" onclick="loadSegmentContent('${file.path}', this)">${file.name} (${file.size})</div>`;
                        });
                    } else {
                        segmentListContainer.innerHTML += `<div>Keine Textsegmente im Ordner gefunden.</div>`;
                    }
                } else {
                    showMessage('segmentEditorMessage', `Fehler beim Laden der Segmente: ${data.error}`, 'error');
                }
            } catch (error) {
                showMessage('segmentEditorMessage', `Netzwerkfehler beim Laden der Segmente: ${error}`, 'error');
            }
        }

        async function loadSegmentContent(filePath, element) {
            selectedSegmentFilePath = filePath;
            if (selectedSegmentElement) {
                selectedSegmentElement.classList.remove('selected');
            }
            selectedSegmentElement = element;
            selectedSegmentElement.classList.add('selected');

            document.getElementById('segmentEditorMessage').innerHTML = '';
            
            try {
                const response = await fetch('/api/get_text_segment_content', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ file_path: filePath })
                });
                const data = await response.json();

                if (response.ok) {
                    document.getElementById('segmentContent').value = data.content;
                    const fileName = filePath.split('/').pop();
                    showMessage('segmentEditorMessage', `Segment '${fileName}' geladen.`, 'info'); 
                } else {
                    showMessage('segmentEditorMessage', `Fehler beim Laden des Inhalts: ${data.error}`, 'error');
                }
            } catch (error) {
                showMessage('segmentEditorMessage', `Netzwerkfehler beim Laden des Inhalts: ${error}`, 'error');
            }
        }

        async function saveSegmentContent() {
            if (!selectedSegmentFilePath) {
                showMessage('segmentEditorMessage', 'Bitte zuerst ein Segment zum Bearbeiten auswählen.', 'warning');
                return;
            }

            const content = document.getElementById('segmentContent').value;
            showMessage('segmentEditorMessage', 'Speichere Änderungen...', 'info');

            try {
                const response = await fetch('/api/save_text_segment_content', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ file_path: selectedSegmentFilePath, content: content })
                });
                const data = await response.json();

                if (response.ok && data.status === 'success') {
                    showMessage('segmentEditorMessage', data.message, 'success');
                } else {
                    showMessage('segmentEditorMessage', `Fehler beim Speichern: ${data.message || data.error}`, 'error');
                }
            } catch (error) {
                showMessage('segmentEditorMessage', `Netzwerkfehler beim Speichern: ${error}`, 'error');
            }
        }

        // ======================================
        // Hörbuch Generierung
        // ======================================
        async function scanAudioInputFolder() {
            const inputFolder = document.getElementById('inputFolder').value;
            showMessage('generationStatus', 'Scanne Ordner nach TTS-Ready Chunks...', 'info');
            const fileListContainer = document.getElementById('audioChunkFileListContainer');
            fileListContainer.innerHTML = 'Lade Dateien...';

            try {
                const response = await fetch('/api/scan', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ directory: inputFolder })
                });
                const data = await response.json();

                if (response.ok) {
                    fileListContainer.innerHTML = '<strong>Verfügbare TTS-Chunks:</strong><br>';
                    availableAudioChunks = []; // Liste zurücksetzen
                    if (data.files.length > 0) {
                        data.files.forEach(file => {
                            // Speichern Sie den vollständigen Pfad
                            availableAudioChunks.push(file.path); 
                            fileListContainer.innerHTML += `<div class="file-item" data-filepath="${file.path}" onclick="toggleAudioChunkSelection(this)">${file.name} (${file.size})</div>`;
                        });
                        showMessage('generationStatus', `Ordner erfolgreich gescannt. ${data.files.length} Chunks gefunden.`, 'success');
                    } else {
                        fileListContainer.innerHTML += `<div>Keine .txt Dateien im Ordner gefunden.</div>`;
                        showMessage('generationStatus', `Keine .txt Dateien im Ordner gefunden.`, 'warning');
                    }
                } else {
                    showMessage('generationStatus', `Fehler beim Scannen: ${data.error}`, 'error');
                    fileListContainer.innerHTML = `Fehler: ${data.error}`;
                }
            } catch (error) {
                showMessage('generationStatus', `Netzwerkfehler beim Scannen: ${error}`, 'error');
                fileListContainer.innerHTML = `Netzwerkfehler: ${error}`;
            }
        }

        function toggleAudioChunkSelection(element) {
            element.classList.toggle('selected');
        }

        function selectAllAudioChunks() {
            const items = document.querySelectorAll('#audioChunkFileListContainer .file-item');
            items.forEach(item => item.classList.add('selected'));
        }

        function deselectAllAudioChunks() {
            const items = document.querySelectorAll('#audioChunkFileListContainer .file-item');
            items.forEach(item => item.classList.remove('selected'));
        }

        async function startGeneration() {
            const inputFolder = document.getElementById('inputFolder').value;
            const outputDir = document.getElementById('outputDir').value;
            const refAudio = document.getElementById('refAudio').value;
            const refText = document.getElementById('refText').value;
            const language = document.getElementById('language').value;
            const batchSize = parseInt(document.getElementById('batchSize').value);
            const maxWorkers = parseInt(document.getElementById('maxWorkers').value);

            const selectedChunkElements = document.querySelectorAll('#audioChunkFileListContainer .file-item.selected');
            const specificChunkPaths = Array.from(selectedChunkElements).map(el => el.dataset.filepath);

            if (specificChunkPaths.length === 0) {
                showMessage('generationStatus', 'Bitte wählen Sie mindestens einen Audio-Chunk aus der Liste aus.', 'warning');
                return;
            }

            showMessage('generationStatus', 'Generierung wird gestartet...', 'info');
            updateProgressBar('progressBar', 0, 'currentChunkInfo', '', 0, 0);

            try {
                const response = await fetch('/api/start_generation', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        input_folder: inputFolder,
                        output_dir: outputDir,
                        ref_audio: refAudio,
                        ref_text: refText,
                        language: language,
                        batch_size: batchSize,
                        max_workers: maxWorkers,
                        specific_chunk_paths: specificChunkPaths // Hier die ausgewählten Pfade senden
                    })
                });
                const data = await response.json();

                if (response.ok && data.status === 'success') {
                    currentAudioJobId = data.job_id;
                    showMessage('generationStatus', `Generierung gestartet. Job-ID: ${currentAudioJobId}`, 'info');
                    if (audioStatusInterval) clearInterval(audioStatusInterval);
                    audioStatusInterval = setInterval(getGenerationStatus, 1000);
                } else {
                    showMessage('generationStatus', `Fehler beim Starten der Generierung: ${data.message}`, 'error');
                }
            } catch (error) {
                showMessage('generationStatus', `Netzwerkfehler beim Starten der Generierung: ${error}`, 'error');
            }
        }

        async function getGenerationStatus() {
            if (!currentAudioJobId) return;

            try {
                const response = await fetch(`/api/get_generation_status/${currentAudioJobId}`);
                const data = await response.json();

                if (response.ok && data.status) {
                    showMessage('generationStatus', data.message, data.status_type);
                    updateProgressBar('progressBar', data.progress, 'currentChunkInfo', data.current_chunk, data.current || 0, data.total_chunks || 0);

                    if (data.status === 'complete' || data.status === 'error' || data.status === 'warning') {
                        clearInterval(audioStatusInterval);
                        audioStatusInterval = null;
                        currentAudioJobId = null;
                        if (data.status === 'complete') {
                            showMessage('generationStatus', `Generierung abgeschlossen. Output: ${data.output_path || 'N/A'}`, 'success');
                        }
                    }
                } else {
                    showMessage('generationStatus', `Fehler beim Abrufen des Status: ${data.message}`, 'error');
                    clearInterval(audioStatusInterval);
                    audioStatusInterval = null;
                    currentAudioJobId = null;
                }
            } catch (error) {
                showMessage('generationStatus', `Netzwerkfehler beim Status-Update: ${error}`, 'error');
                clearInterval(audioStatusInterval);
                audioStatusInterval = null;
                currentAudioJobId = null;
            }
        }

        // ======================================
        // Clear Status Funktionen für alle Sektionen
        // ======================================
        function clearAudioStatus() {
            clearInterval(audioStatusInterval); audioStatusInterval = null; currentAudioJobId = null;
            document.getElementById('generationStatus').innerText = 'Bereit.';
            document.getElementById('progressBar').style.width = '0%'; document.getElementById('progressBar').innerText = '0%';
            document.getElementById('currentChunkInfo').innerText = '';
            document.getElementById('audioErrorMessage').innerText = '';
            document.getElementById('audioChunkFileListContainer').innerHTML = 'Bitte Ordner scannen, um Chunks anzuzeigen.';
        }
        function clearManuscriptStatus() {
            clearInterval(manuscriptStatusInterval); manuscriptStatusInterval = null; currentManuscriptJobId = null;
            document.getElementById('manuscriptStatus').innerText = 'Bereit.';
            document.getElementById('manuscriptProgressBar').style.width = '0%'; document.getElementById('manuscriptProgressBar').innerText = '0%';
            document.getElementById('manuscriptCurrentItemInfo').innerText = '';
            document.getElementById('manuscriptErrorMessage').innerText = '';
            document.getElementById('manuscriptFileListContainer').style.display = 'none';
            document.getElementById('manuscriptOutputFile').value = '';
        }
        function clearSubchapterStatus() {
            clearInterval(subchapterStatusInterval); subchapterStatusInterval = null; currentSubchapterJobId = null;
            document.getElementById('subchapterStatus').innerText = 'Bereit.';
            document.getElementById('subchapterProgressBar').style.width = '0%'; document.getElementById('subchapterProgressBar').innerText = '0%';
            document.getElementById('subchapterCurrentItemInfo').innerText = '';
            document.getElementById('subchapterErrorMessage').innerText = '';
            document.getElementById('subchapterInputFileListContainer').style.display = 'none';
        }
        function clearSentenceChunkingStatus() {
            clearInterval(sentenceChunkingStatusInterval); sentenceChunkingStatusInterval = null; currentSentenceChunkingJobId = null;
            document.getElementById('sentenceChunkingStatus').innerText = 'Bereit.';
            document.getElementById('sentenceChunkingProgressBar').style.width = '0%'; document.getElementById('sentenceChunkingProgressBar').innerText = '0%';
            document.getElementById('sentenceChunkingCurrentItemInfo').innerText = '';
            document.getElementById('sentenceChunkingErrorMessage').innerText = '';
            document.getElementById('sentenceChunkingInputFileListContainer').style.display = 'none';
        }
        function clearTtsFormattingStatus() {
            clearInterval(ttsFormattingStatusInterval); ttsFormattingStatusInterval = null; currentTtsFormattingJobId = null;
            document.getElementById('ttsFormattingStatus').innerText = 'Bereit.';
            document.getElementById('ttsFormattingProgressBar').style.width = '0%'; document.getElementById('ttsFormattingProgressBar').innerText = '0%';
            document.getElementById('ttsFormattingCurrentItemInfo').innerText = '';
            document.getElementById('ttsFormattingErrorMessage').innerText = '';
            document.getElementById('ttsFormatInputFileListContainer').style.display = 'none';
        }


        // Exponiere Funktionen global, damit onclick-Attribute sie finden können
        window.scanManuscriptFolder = scanManuscriptFolder;
        window.selectManuscriptFile = selectManuscriptFile;
        window.startManuscriptProcessing = startManuscriptProcessing;
        window.getManuscriptProcessingStatus = getManuscriptProcessingStatus; 
        window.clearManuscriptStatus = clearManuscriptStatus;

        window.scanSubchapterInputFolder = scanSubchapterInputFolder;
        window.startSubchapterSplitting = startSubchapterSplitting;
        window.getSubchapterSplittingStatus = getSubchapterSplittingStatus;
        window.clearSubchapterStatus = clearSubchapterStatus;

        window.scanSentenceChunkingInputFolder = scanSentenceChunkingInputFolder;
        window.startSentenceChunking = startSentenceChunking;
        window.getSentenceChunkingStatus = getSentenceChunkingStatus;
        window.clearSentenceChunkingStatus = clearSentenceChunkingStatus;

        window.scanTtsFormatInputFolder = scanTtsFormatInputFolder;
        window.startTtsFormatting = startTtsFormatting;
        window.getTtsFormattingStatus = getTtsFormattingStatus;
        window.clearTtsFormattingStatus = clearTtsFormattingStatus;

        window.listSegments = listSegments;
        window.loadSegmentContent = loadSegmentContent;
        window.saveSegmentContent = saveSegmentContent;

        window.scanAudioInputFolder = scanAudioInputFolder;
        window.toggleAudioChunkSelection = toggleAudioChunkSelection;
        window.selectAllAudioChunks = selectAllAudioChunks;
        window.deselectAllAudioChunks = deselectAllAudioChunks;
        window.startGeneration = startGeneration;
        window.getGenerationStatus = getGenerationStatus;
        window.clearAudioStatus = clearAudioStatus;

        // Initialisierung beim Laden der Seite
        document.addEventListener('DOMContentLoaded', () => {
            listSegments(); // Lade Segmente im Editor beim Start
            scanAudioInputFolder(); // Lade Audio-Chunks beim Start
        });