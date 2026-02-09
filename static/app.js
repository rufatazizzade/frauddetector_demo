const API_BASE = '/api/v1';
let currentDocId = null;

// DOM Elements
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const uploadSection = document.getElementById('upload-section');
const loadingSection = document.getElementById('loading-section');
const resultSection = document.getElementById('result-section');

// Utils
function show(el) { el.classList.remove('hidden'); }
function hide(el) { el.classList.add('hidden'); }

// Drag & Drop
dropZone.addEventListener('click', () => fileInput.click());
dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('dragover');
});
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));
dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('dragover');
    handleFiles(e.dataTransfer.files);
});
fileInput.addEventListener('change', (e) => handleFiles(e.target.files));

async function handleFiles(files) {
    if (files.length === 0) return;
    const file = files[0];
    
    // UI Update
    hide(uploadSection);
    show(loadingSection);
    
    // Upload
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const res = await fetch(`${API_BASE}/documents/upload`, {
            method: 'POST',
            body: formData
        });
        
        if (!res.ok) throw new Error('Upload failed');
        const data = await res.json();
        currentDocId = data.document_id;
        
        // Poll
        pollStatus(currentDocId);
        
    } catch (e) {
        showError(e.message);
    }
}

async function pollStatus(docId) {
    const interval = setInterval(async () => {
        try {
            const res = await fetch(`${API_BASE}/documents/${docId}`);
            const data = await res.json();
            
            if (data.status === 'completed') {
                clearInterval(interval);
                renderResults(data.risk_analysis);
            } else if (data.status === 'failed') {
                clearInterval(interval);
                showError('Analysis failed on server.');
            }
        } catch (e) {
            clearInterval(interval);
            showError('Connection lost.');
        }
    }, 1000);
}

function renderResults(analysis) {
    hide(loadingSection);
    show(resultSection);
    
    const decision = analysis.decision; // approve, review, reject
    const header = document.getElementById('result-header');
    const title = document.getElementById('final-decision');
    const score = document.getElementById('risk-score');
    
    // Reset classes
    header.className = 'result-header ' + decision.toLowerCase();
    
    title.innerText = decision.toUpperCase();
    score.innerText = `Final Risk Score: ${(analysis.final_risk_score * 100).toFixed(1)}%`;
    
    // Scores
    document.getElementById('cv-score-ring').innerText = (analysis.cv_fraud_score * 100).toFixed(0) + '%';
    document.getElementById('sem-score-ring').innerText = (analysis.semantic_score * 100).toFixed(0) + '%';
    document.getElementById('beh-score-ring').innerText = (analysis.behavior_anomaly_score * 100).toFixed(0) + '%';
    
    // Flags
    const list = document.getElementById('flags-list');
    list.innerHTML = '';
    if (analysis.flags && analysis.flags.length > 0) {
        analysis.flags.forEach(flag => {
            const li = document.createElement('li');
            li.innerText = flag.replace(/_/g, ' ');
            list.appendChild(li);
        });
    } else {
        list.innerText = "No flags detected.";
    }
}

function resetApp() {
    currentDocId = null;
    hide(resultSection);
    hide(loadingSection);
    show(uploadSection);
    fileInput.value = '';
}

function showError(msg) {
    alert(msg);
    resetApp();
}

// Analytics / Feedback
function showFeedback() {
    show(document.getElementById('feedback-modal'));
}

function closeFeedback() {
    hide(document.getElementById('feedback-modal'));
}

async function submitFeedback(decision) {
    const comment = document.getElementById('feedback-comment').value;
    
    try {
        await fetch(`${API_BASE}/admin/${currentDocId}/feedback`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                actual_decision: decision,
                comments: comment,
                reviewer_id: "web-user"
            })
        });
        alert('Feedback submitted!');
        closeFeedback();
    } catch (e) {
        alert('Failed to submit feedback');
    }
}
