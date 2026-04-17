document.addEventListener('DOMContentLoaded', () => {
    // ----------------------------------------------------
    // CUSTOM CURSOR LOGIC
    // ----------------------------------------------------
    const cursor = document.getElementById('cursor');
    const interactiveElements = document.querySelectorAll('.interactive');

    document.addEventListener('mousemove', (e) => {
        cursor.style.transform = `translate(${e.clientX}px, ${e.clientY}px) translate(-50%, -50%)`;
    });

    interactiveElements.forEach(el => {
        el.addEventListener('mouseenter', () => cursor.classList.add('hovering'));
        el.addEventListener('mouseleave', () => cursor.classList.remove('hovering'));
    });

    // ----------------------------------------------------
    // 3D FULL-PAGE PARALLAX & CONTINUOUS BREATHING
    // ----------------------------------------------------
    const decorImages = document.querySelectorAll('.decor-img');
    const centerX = window.innerWidth / 2;
    const centerY = window.innerHeight / 2;

    let targetX = centerX;
    let targetY = centerY;
    let currentX = centerX;
    let currentY = centerY;

    document.addEventListener('mousemove', (e) => {
        targetX = e.clientX;
        targetY = e.clientY;
    });

    function renderLoop() {
        // Smoothly interpolate current towards target
        currentX += (targetX - currentX) * 0.1;
        currentY += (targetY - currentY) * 0.1;

        const time = Date.now() * 0.0015; // Animation speed

        decorImages.forEach((img, index) => {
            // Mouse parallax calculation (Restored so it reacts to cursor)
            const speed = 0.02; 
            const pX = (currentX - centerX) * speed;
            const pY = (currentY - centerY) * speed;
            
            // Continuous breathing math (Kept extremely subtle)
            const floatY = Math.sin(time + index * 2) * 2; // Barely perceptible ambient bobbing
            const floatRot = Math.cos(time * 0.8 + index) * 0.2; // Virtually zero
            
            // 3D rotation based on cursor (Restored)
            const rotateX = -(currentY - centerY) * 0.01; 
            const rotateY = (currentX - centerX) * 0.01;

            img.style.transform = `translate(${pX}px, ${pY + floatY}px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) rotateZ(${floatRot}deg)`;
        });

        requestAnimationFrame(renderLoop);
    }

    renderLoop();

    // ----------------------------------------------------
    // API CHAT LOGIC
    // ----------------------------------------------------
    const chatMessages = document.getElementById('chat-messages');
    const userInput = document.getElementById('user-input');
    const sendButton = document.getElementById('send-button');
    const resultsModal = document.getElementById('results-modal');
    const resultsContent = document.getElementById('results-content');
    const closeModalBtn = document.getElementById('close-modal');

    let history = [];
    let currentFields = {};
    let isTyping = false;

    function escapeHtml(s) {
        return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    }

    function renderInline(s) {
        s = s.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        s = s.replace(/\*(.*?)\*/g, '<em>$1</em>');
        return s;
    }

    // Render markdown: supports tables, bold/italic, and paragraphs.
    function formatText(text) {
        const lines = text.split('\n');
        const out = [];
        let i = 0;
        let para = [];

        const flushPara = () => {
            if (!para.length) return;
            const joined = para.join('<br>');
            out.push(`<p>${renderInline(joined)}</p>`);
            para = [];
        };

        const isTableRow = (line) => /^\s*\|.*\|\s*$/.test(line);
        const isTableSeparator = (line) => /^\s*\|?[\s:|-]+\|?\s*$/.test(line) && line.includes('-');

        while (i < lines.length) {
            const line = lines[i];

            // Detect table: header row + separator row
            if (isTableRow(line) && i + 1 < lines.length && isTableSeparator(lines[i + 1])) {
                flushPara();
                const headerCells = line.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
                i += 2; // skip header + separator
                const rows = [];
                while (i < lines.length && isTableRow(lines[i])) {
                    const cells = lines[i].trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
                    rows.push(cells);
                    i++;
                }
                const thead = '<thead><tr>' + headerCells.map(c => `<th>${renderInline(escapeHtml(c))}</th>`).join('') + '</tr></thead>';
                const tbody = '<tbody>' + rows.map(r => '<tr>' + r.map(c => `<td>${renderInline(escapeHtml(c))}</td>`).join('') + '</tr>').join('') + '</tbody>';
                out.push(`<div class="table-wrap"><table class="scheme-table">${thead}${tbody}</table></div>`);
                continue;
            }

            if (line.trim() === '') {
                flushPara();
            } else {
                para.push(line);
            }
            i++;
        }
        flushPara();
        return out.join('');
    }

    function appendMessage(sender, text) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${sender}`;

        const bubble = document.createElement('div');
        bubble.className = 'bubble';
        bubble.innerHTML = formatText(text);

        msgDiv.appendChild(bubble);
        chatMessages.appendChild(msgDiv);

        // Scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function removeLoading() {
        const loaders = document.querySelectorAll('.loading');
        loaders.forEach(l => l.remove());
    }

    function showLoading() {
        const msgDiv = document.createElement('div');
        msgDiv.className = 'message kalam loading';
        const bubble = document.createElement('div');
        bubble.className = 'bubble';
        bubble.innerText = 'Kalam is typing...';
        msgDiv.appendChild(bubble);
        chatMessages.appendChild(msgDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    async function sendChat(messageText) {
        if (isTyping) return;

        isTyping = true;
        sendButton.style.opacity = '0.5';

        if (messageText) {
            appendMessage('user', messageText);
            userInput.value = '';
        }

        showLoading();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    message: messageText,
                    history: history,
                    fields: currentFields
                })
            });

            const data = await response.json();

            removeLoading();

            // Update state from response (even error responses include these)
            if (data.history) history = data.history;
            if (data.fields) currentFields = data.fields;

            if (data.reply) {
                appendMessage('kalam', data.reply);
            }

            if (data.ready && data.results) {
                resultsContent.innerHTML = formatText(data.results);
                resultsModal.classList.remove('hidden');
            }

        } catch (error) {
            console.error(error);
            removeLoading();
            appendMessage('kalam', 'Error connecting to the server. Is it running?');
        }

        isTyping = false;
        sendButton.style.opacity = '1';
        userInput.focus();
    }

    // Initialize greeting
    chatMessages.innerHTML = '';
    sendChat('');

    // Event listeners
    sendButton.addEventListener('click', () => {
        const text = userInput.value.trim();
        if (text) sendChat(text);
    });

    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            const text = userInput.value.trim();
            if (text) sendChat(text);
        }
    });

    closeModalBtn.addEventListener('click', () => {
        resultsModal.classList.add('hidden');
    });

});
