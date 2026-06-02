document.addEventListener('DOMContentLoaded', () => {
    const resumeInput = document.getElementById('resumeInput');
    const fileName = document.getElementById('fileName');
    const uploadLabel = document.querySelector('.upload-label');
    const submitBtn = document.getElementById('submitBtn');
    const uploadForm = document.getElementById('uploadForm');

    const progressSection = document.getElementById('progressSection');
    const logOutput = document.getElementById('logOutput');
    const spinner = document.getElementById('spinner');
    const viewResultsBtn = document.getElementById('viewResultsBtn');
    const absolutePathInfo = document.getElementById('absolutePathInfo');

    // Drag and Drop styling
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadLabel.addEventListener(eventName, preventDefaults, false);
    });

    function preventDefaults(e) {
        e.preventDefault();
        e.stopPropagation();
    }

    ['dragenter', 'dragover'].forEach(eventName => {
        uploadLabel.addEventListener(eventName, () => uploadLabel.classList.add('dragover'), false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        uploadLabel.addEventListener(eventName, () => uploadLabel.classList.remove('dragover'), false);
    });

    uploadLabel.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length) {
            resumeInput.files = files;
            updateFileName();
        }
    });

    // File input change
    resumeInput.addEventListener('change', updateFileName);

    function updateFileName() {
        if (resumeInput.files.length > 0) {
            fileName.textContent = resumeInput.files[0].name;
            submitBtn.disabled = false;
        } else {
            fileName.textContent = 'Click to select PDF';
            submitBtn.disabled = true;
        }
    }

    // Form submission
    uploadForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!resumeInput.files.length) return;

        // Reset UI
        submitBtn.disabled = true;
        submitBtn.textContent = 'Uploading...';
        progressSection.style.display = 'block';
        logOutput.innerHTML = '';
        viewResultsBtn.style.display = 'none';
        absolutePathInfo.style.display = 'none';
        spinner.style.display = 'block';

        const formData = new FormData();
        formData.append('resume', resumeInput.files[0]);

        try {
            // Upload the file
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });
            const data = await response.json();

            if (response.ok) {
                appendLog('File uploaded successfully. Starting AI Agent...');
                startAgentStream();
            } else {
                appendLog(`Error: ${data.error}`, true);
                resetSubmitBtn();
            }
        } catch (error) {
            appendLog(`Network Error: ${error.message}`, true);
            resetSubmitBtn();
        }
    });

    function startAgentStream() {
        const eventSource = new EventSource('/run-agent');

        eventSource.onmessage = function (event) {
            if (event.data === "DONE") {
                eventSource.close();
                finishExecution();
            } else {
                appendLog(event.data);
            }
        };

        eventSource.onerror = function (error) {
            appendLog('Connection to agent stream lost or interrupted.', true);
            eventSource.close();
            resetSubmitBtn();
        };
    }

    function appendLog(text, isError = false) {
        const line = document.createElement('div');
        line.className = 'log-line';
        line.textContent = text;
        if (isError) line.style.color = '#ef4444';

        logOutput.appendChild(line);
        logOutput.scrollTop = logOutput.scrollHeight;
    }

    function finishExecution() {
        spinner.style.display = 'none';
        viewResultsBtn.style.display = 'block';
        absolutePathInfo.style.display = 'block';
        submitBtn.textContent = 'Agent Finished';
        appendLog('\n--- Execution Complete ---');
    }

    function resetSubmitBtn() {
        spinner.style.display = 'none';
        submitBtn.disabled = false;
        submitBtn.textContent = 'Launch AI Agent';
    }
});
