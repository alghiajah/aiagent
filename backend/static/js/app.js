document.addEventListener('DOMContentLoaded', () => {
    // === STATE MANAGEMENT ===
    let appStatus = {
        openai_status: 'simulated',
        gemini_status: 'simulated',
        deepseek_status: 'simulated',
        force_simulation: true
    };
    let messageCounter = 0;

    // === DOM ELEMENTS ===
    const navItems = document.querySelectorAll('.sidebar-nav .nav-item');
    const contentPanels = document.querySelectorAll('.content-panel');
    
    // Status Widgets
    const statusChatGPT = document.getElementById('status-chatgpt');
    const statusDeepSeek = document.getElementById('status-deepseek');
    const statusGemini = document.getElementById('status-gemini');

    // Panel Obrolan (Chat)
    const chatModelOptions = document.querySelectorAll('.model-option');
    const chatForm = document.getElementById('chat-form');
    const chatInput = document.getElementById('chat-input');
    const chatMessages = document.getElementById('chat-messages');
    const chatSubmitButton = chatForm.querySelector('button[type="submit"]');

    // Panel AI Battle (Compare)
    const battleForm = document.getElementById('battle-form');
    const battleInput = document.getElementById('battle-input');
    const colChatGPT = document.getElementById('col-chatgpt');
    const colGemini = document.getElementById('col-gemini');
    const colDeepSeek = document.getElementById('col-deepseek');

    // Panel Riwayat (History)
    const btnRefreshHistory = document.getElementById('btn-refresh-history');
    const historyTableBody = document.getElementById('history-table-body');

    // Panel Pengaturan (Settings)
    const settingsForm = document.getElementById('settings-form');
    const fieldForceSimulation = document.getElementById('field-force-simulation');
    const fieldGeminiKey = document.getElementById('field-gemini-key');
    const fieldOpenAIKey = document.getElementById('field-openai-key');
    const fieldDeepSeekKey = document.getElementById('field-deepseek-key');

    // Modal
    const detailModal = document.getElementById('detail-modal');
    const btnCloseModal = document.getElementById('btn-close-modal');
    const modalTitle = document.getElementById('modal-title');
    const modalMetaModel = document.getElementById('modal-meta-model');
    const modalMetaLatency = document.getElementById('modal-meta-latency');
    const modalMetaTime = document.getElementById('modal-meta-time');
    const modalPromptContent = document.getElementById('modal-prompt-content');
    const modalResponseContent = document.getElementById('modal-response-content');

    // === TOAST SYSTEM ===
    function showToast(message, type = 'success') {
        const container = document.getElementById('toast-container');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        container.appendChild(toast);
        
        // Hapus element setelah animasi selesai (3 detik)
        setTimeout(() => {
            toast.remove();
        }, 3000);
    }

    // === NAVIGATION LOGIC ===
    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const targetId = item.getAttribute('data-target');
            
            // Ubah class active di navigasi
            navItems.forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');
            
            // Tampilkan panel yang sesuai
            contentPanels.forEach(panel => {
                panel.classList.remove('active');
                if (panel.id === targetId) {
                    panel.classList.add('active');
                }
            });

            // Trigger action khusus panel
            if (targetId === 'history-panel') {
                loadHistory();
            }
        });
    });

    // === MODEL SELECTOR LOGIC (SINGLE CHAT) ===
    chatModelOptions.forEach(option => {
        option.addEventListener('click', () => {
            chatModelOptions.forEach(opt => opt.classList.remove('active'));
            option.classList.add('active');
            const radio = option.querySelector('input[type="radio"]');
            if (radio) radio.checked = true;
        });
    });

    // === FETCH STATUS KONEKSI AI ===
    async function fetchStatus() {
        try {
            const response = await fetch('/api/status');
            if (response.ok) {
                appStatus = await response.json();
                updateStatusUI();
            }
        } catch (error) {
            console.error('Gagal mengambil status:', error);
        }
    }

    function updateStatusUI() {
        const updateWidget = (element, status) => {
            const dot = element.querySelector('.status-dot');
            const badge = element.querySelector('.status-badge');
            
            dot.className = `status-dot ${status}`;
            if (status === 'real') {
                badge.textContent = 'Aktif (API)';
                badge.style.color = '#10b981';
                badge.style.backgroundColor = 'rgba(16, 185, 129, 0.1)';
            } else {
                badge.textContent = 'Simulasi';
                badge.style.color = '#f59e0b';
                badge.style.backgroundColor = 'rgba(245, 158, 11, 0.1)';
            }
        };

        updateWidget(statusChatGPT, appStatus.openai_status);
        updateWidget(statusDeepSeek, appStatus.deepseek_status);
        updateWidget(statusGemini, appStatus.gemini_status);

        // Update di form settings
        fieldForceSimulation.checked = appStatus.force_simulation;
    }

    // === SINGLE CHAT INTERACTION ===
    chatForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const prompt = chatInput.value.trim();
        if (!prompt) return;
        chatSubmitButton.disabled = true;
        chatInput.disabled = true;

        // Ambil model terpilih
        const selectedModelInput = document.querySelector('input[name="chat-model"]:checked');
        const model = selectedModelInput.value;
        const modelLabel = selectedModelInput.closest('.model-option').querySelector('.model-title').textContent;

        // Tampilkan prompt user di bubble chat
        appendMessage('user', 'Anda', escapeHtml(prompt));
        chatInput.value = '';

        // Tampilkan bubble loading asisten
        const loadingId = appendMessage('assistant', modelLabel, '<div class="loading-battle"><div class="spinner"></div><span>AI sedang merespon...</span></div>');
        chatMessages.scrollTop = chatMessages.scrollHeight;

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt, model })
            });

            if (response.ok) {
                const data = await response.json();
                // Render jawaban aslinya (konversi Markdown ke HTML)
                const htmlContent = marked.parse(data.response);
                updateMessage(loadingId, htmlContent, `${data.model} &bull; ${data.latency} detik` + (data.is_mock ? ' (Simulasi)' : ''));
            } else {
                const errorData = await response.json();
                updateMessage(loadingId, `<span style="color:var(--danger)">Gagal memproses permintaan: ${errorData.detail || 'Error tidak dikenal'}</span>`, 'Error');
            }
        } catch (error) {
            updateMessage(loadingId, '<span style="color:var(--danger)">Terjadi masalah jaringan saat menghubungi server.</span>', 'Error');
        } finally {
            chatSubmitButton.disabled = false;
            chatInput.disabled = false;
            chatInput.focus();
        }
        chatMessages.scrollTop = chatMessages.scrollHeight;
    });

    function appendMessage(sender, senderLabel, content) {
        messageCounter += 1;
        const id = `msg-${Date.now()}-${messageCounter}`;
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${sender}`;
        msgDiv.id = id;
        
        msgDiv.innerHTML = `
            <div class="message-sender">${senderLabel}</div>
            <div class="message-content">${content}</div>
        `;
        chatMessages.appendChild(msgDiv);
        return id;
    }

    function updateMessage(id, newContent, newMeta = '') {
        const msgDiv = document.getElementById(id);
        if (msgDiv) {
            const contentDiv = msgDiv.querySelector('.message-content');
            contentDiv.innerHTML = newContent;
            
            if (newMeta) {
                let metaDiv = msgDiv.querySelector('.message-meta');
                if (!metaDiv) {
                    metaDiv = document.createElement('div');
                    metaDiv.className = 'message-meta';
                    msgDiv.appendChild(metaDiv);
                }
                metaDiv.innerHTML = newMeta;
            }
        }
    }

    // === AI BATTLE / COMPARE INTERACTION ===
    battleForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const prompt = battleInput.value.trim();
        if (!prompt) return;

        // Reset Tampilan Kolom Battle
        const resetColumn = (columnEl, title) => {
            columnEl.classList.remove('fastest');
            const headerStatus = columnEl.querySelector('.col-status');
            headerStatus.textContent = 'Memproses...';
            
            const body = columnEl.querySelector('.column-body');
            body.innerHTML = `
                <div class="loading-battle">
                    <div class="spinner"></div>
                    <span>Sedang memikirkan jawaban...</span>
                </div>
            `;
            
            const footerTime = columnEl.querySelector('.metric-time');
            footerTime.textContent = 'Latency: --';
        };

        resetColumn(colChatGPT, 'ChatGPT');
        resetColumn(colGemini, 'Gemini');
        resetColumn(colDeepSeek, 'DeepSeek');
        battleInput.value = '';

        try {
            const response = await fetch('/api/compare', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ prompt })
            });

            if (response.ok) {
                const data = await response.json();
                
                // Render jawaban masing-masing model
                const renderResult = (columnEl, resultData, name) => {
                    const statusText = columnEl.querySelector('.col-status');
                    statusText.innerHTML = `${resultData.model}` + (resultData.is_mock ? ' <span style="color:var(--warning)">(Simulasi)</span>' : ' <span style="color:var(--success)">(API)</span>');
                    
                    const body = columnEl.querySelector('.column-body');
                    body.innerHTML = marked.parse(resultData.response);
                    
                    const footerTime = columnEl.querySelector('.metric-time');
                    footerTime.textContent = `Latency: ${resultData.latency} detik`;
                };

                renderResult(colChatGPT, data.results.chatgpt, 'ChatGPT');
                renderResult(colGemini, data.results.gemini, 'Gemini');
                renderResult(colDeepSeek, data.results.deepseek, 'DeepSeek');

                // Cari yang tercepat (latency terkecil)
                const gptTime = data.results.chatgpt.latency;
                const geminiTime = data.results.gemini.latency;
                const deepseekTime = data.results.deepseek.latency;

                const minTime = Math.min(gptTime, geminiTime, deepseekTime);

                // Highlight yang tercepat
                if (gptTime === minTime) {
                    highlightFastest(colChatGPT);
                } else if (geminiTime === minTime) {
                    highlightFastest(colGemini);
                } else {
                    highlightFastest(colDeepSeek);
                }

                showToast('Adu AI Selesai! Bandingkan jawaban di layar.', 'success');
            } else {
                showToast('Gagal memproses perbandingan AI.', 'danger');
            }
        } catch (error) {
            showToast('Terjadi kesalahan jaringan pada server.', 'danger');
        }
    });

    function highlightFastest(columnEl) {
        columnEl.classList.add('fastest');
        const footer = columnEl.querySelector('.column-footer');
        
        // Tambahkan badge pemenang
        const badge = document.createElement('span');
        badge.className = 'badge-fastest';
        badge.textContent = 'Tercepat ⚡';
        footer.appendChild(badge);
    }

    // === DATABASE HISTORY LOGIC ===
    async function loadHistory() {
        historyTableBody.innerHTML = '<tr><td colspan="6" class="table-placeholder">Memuat riwayat dari database SQLite...</td></tr>';
        
        try {
            const response = await fetch('/api/history?limit=50');
            if (response.ok) {
                const historyList = await response.json();
                
                if (historyList.length === 0) {
                    historyTableBody.innerHTML = '<tr><td colspan="6" class="table-placeholder">Belum ada riwayat percakapan di database.</td></tr>';
                    return;
                }

                historyTableBody.innerHTML = '';
                historyList.forEach(item => {
                    const tr = document.createElement('tr');
                    
                    // Format waktu agar lebih mudah dibaca
                    const date = new Date(item.created_at);
                    const timeString = date.toLocaleTimeString('id-ID', { hour: '2-digit', minute: '2-digit' }) + ' - ' + date.toLocaleDateString('id-ID', { day: '2-digit', month: 'short' });
                    
                    // Tentukan kelas badge model
                    let modelClass = 'gemini';
                    if (item.model.toLowerCase().includes('chatgpt')) modelClass = 'chatgpt';
                    if (item.model.toLowerCase().includes('deepseek')) modelClass = 'deepseek';

                    tr.innerHTML = `
                        <td>${item.id}</td>
                        <td>${timeString}</td>
                        <td><span class="badge-model ${modelClass}">${item.model}</span></td>
                        <td>⏱️ ${item.latency}s</td>
                        <td><div class="history-prompt-text">${escapeHtml(item.prompt)}</div></td>
                        <td><button class="btn btn-secondary btn-sm btn-detail" data-id="${item.id}">Detail</button></td>
                    `;

                    // Simpan data detail di dataset button untuk dibuka di modal
                    const btn = tr.querySelector('.btn-detail');
                    btn.addEventListener('click', () => showDetailModal(item));

                    historyTableBody.appendChild(tr);
                });
            } else {
                historyTableBody.innerHTML = '<tr><td colspan="6" class="table-placeholder" style="color:var(--danger)">Gagal mengambil data dari database.</td></tr>';
            }
        } catch (error) {
            historyTableBody.innerHTML = '<tr><td colspan="6" class="table-placeholder" style="color:var(--danger)">Gagal menghubungkan ke database server.</td></tr>';
        }
    }

    btnRefreshHistory.addEventListener('click', loadHistory);

    // === SETTINGS FORM ACTION ===
    settingsForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const payload = {
            force_simulation: fieldForceSimulation.checked,
            openai_key: fieldOpenAIKey.value.trim() || null,
            gemini_key: fieldGeminiKey.value.trim() || null,
            deepseek_key: fieldDeepSeekKey.value.trim() || null
        };

        try {
            const response = await fetch('/api/settings', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });

            if (response.ok) {
                appStatus = await response.json();
                updateStatusUI();
                showToast('Pengaturan API Key berhasil disimpan!', 'success');
                
                // Bersihkan password input setelah simpan (demi keamanan tampilan)
                fieldOpenAIKey.value = '';
                fieldGeminiKey.value = '';
                fieldDeepSeekKey.value = '';
            } else {
                showToast('Gagal memperbarui pengaturan server.', 'danger');
            }
        } catch (error) {
            showToast('Koneksi server gagal.', 'danger');
        }
    });

    // === MODAL POPUP LOGIC ===
    function showDetailModal(item) {
        modalTitle.textContent = `Detail Riwayat API - Transaksi #${item.id}`;
        modalMetaModel.textContent = item.model;
        modalMetaLatency.textContent = `${item.latency} detik`;
        
        const date = new Date(item.created_at);
        modalMetaTime.textContent = date.toLocaleString('id-ID');
        
        modalPromptContent.textContent = item.prompt;
        
        // Render respon markdown ke HTML
        modalResponseContent.innerHTML = marked.parse(item.response);
        
        detailModal.classList.add('active');
    }

    function closeModal() {
        detailModal.classList.remove('active');
    }

    btnCloseModal.addEventListener('click', closeModal);
    
    // Close modal if user clicks outside of modal-content
    window.addEventListener('click', (e) => {
        if (e.target === detailModal) {
            closeModal();
        }
    });

    // === HELPERS ===
    function escapeHtml(text) {
        return text
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }

    // === INITIALIZATION ===
    fetchStatus();
});
