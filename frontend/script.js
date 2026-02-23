const API_BASE = 'http://127.0.0.1:5000/api';

// State
let transactions = [];
let categoryChart, trendChart;

const COLORS = {
    'Food & Dining': '#f87171',
    'Fuel': '#fb923c',
    'Entertainment': '#fbbf24',
    'Utilities': '#34d399',
    'Shopping': '#60a5fa',
    'Subscriptions': '#a78bfa',
    'Other': '#94a3b8'
};

// Elements
const expenseForm = document.getElementById('expense-form');
const receiptFile = document.getElementById('receipt-file');
const scanBtn = document.getElementById('scan-btn');
const scanStatus = document.getElementById('scan-status');

const insightsList = document.getElementById('insights-list');
const forecastList = document.getElementById('forecast-list');

const goalsContainer = document.getElementById('goals-container');
const addGoalBtn = document.getElementById('add-goal-btn');
const goalModal = document.getElementById('goal-modal');
const closeModalBtn = document.getElementById('close-modal-btn');
const saveGoalBtn = document.getElementById('save-goal-btn');

const chatToggle = document.getElementById('chatbot-toggle');
const chatWindow = document.getElementById('chatbot-window');
const chatInput = document.getElementById('chat-input');
const chatSend = document.getElementById('chat-send');
const chatMessages = document.getElementById('chat-messages');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initCharts();
    fetchData();
    setupEventListeners();
});

function initCharts() {
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.font.family = 'Inter';

    const catCtx = document.getElementById('categoryChart').getContext('2d');
    categoryChart = new Chart(catCtx, {
        type: 'doughnut',
        data: { labels: [], datasets: [{ data: [], backgroundColor: Object.values(COLORS), borderWidth: 0 }] },
        options: { responsive: true, maintainAspectRatio: false, plugins: { legend: { position: 'right' } }, cutout: '75%' }
    });

    const trendCtx = document.getElementById('trendChart').getContext('2d');
    trendChart = new Chart(trendCtx, {
        type: 'line',
        data: { labels: [], datasets: [] },
        options: {
            responsive: true, maintainAspectRatio: false,
            scales: {
                y: { grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { display: false } }
            },
            elements: { line: { tension: 0.4 } }
        }
    });
}

function updateCharts() {
    if (!transactions.length) return;

    // Category Chart update
    const catTotals = {};
    transactions.forEach(t => {
        catTotals[t.Category] = (catTotals[t.Category] || 0) + t.Amount;
    });

    categoryChart.data.labels = Object.keys(catTotals);
    categoryChart.data.datasets[0].data = Object.values(catTotals);
    categoryChart.data.datasets[0].backgroundColor = Object.keys(catTotals).map(c => COLORS[c] || COLORS['Other']);
    categoryChart.update();

    // Trend Chart update (daily sum)
    const dailyTotals = {};
    transactions.forEach(t => {
        const date = t.Date.split(' ')[0];
        dailyTotals[date] = (dailyTotals[date] || 0) + t.Amount;
    });

    // sort dates
    const sortedDates = Object.keys(dailyTotals).sort();
    trendChart.data.labels = sortedDates.slice(-15); // Last 15 days
    trendChart.data.datasets = [{
        label: 'Daily Spending (₹)',
        data: sortedDates.slice(-15).map(d => dailyTotals[d]),
        borderColor: '#3b82f6',
        backgroundColor: 'rgba(59, 130, 246, 0.1)',
        fill: true,
        pointBackgroundColor: '#fff'
    }];
    trendChart.update();
}

async function fetchData() {
    try {
        const [txRes, insightsRes, forecastRes, goalsRes] = await Promise.all([
            fetch(`${API_BASE}/expenses`),
            fetch(`${API_BASE}/savings-suggestions`),
            fetch(`${API_BASE}/budget-forecast`),
            fetch(`${API_BASE}/goals`)
        ]);

        if (txRes.ok) {
            transactions = await txRes.json();
            updateCharts();
        }

        if (insightsRes.ok) {
            const data = await insightsRes.json();
            renderInsights(data.advice);
        }

        if (forecastRes.ok) {
            const data = await forecastRes.json();
            renderForecast(data);
        }

        if (goalsRes.ok) {
            const data = await goalsRes.json();
            renderGoals(data);
        }
    } catch (e) {
        console.error("Failed to fetch initial data", e);
    }
}

function renderInsights(advice) {
    insightsList.innerHTML = '';
    if (!advice || !advice.length) {
        insightsList.innerHTML = '<div class="insight-card">No insights available right now.</div>';
        return;
    }
    advice.forEach(text => {
        const el = document.createElement('div');
        el.className = 'insight-card';
        el.textContent = text;
        insightsList.appendChild(el);
    });
}

function renderForecast(forecasts) {
    forecastList.innerHTML = '';
    const keys = Object.keys(forecasts);
    if (!keys.length) {
        forecastList.innerHTML = '<div class="insight-card">Enough data not available for forecasting.</div>';
        return;
    }
    keys.forEach(cat => {
        const el = document.createElement('div');
        el.className = 'insight-card';
        el.innerHTML = `<strong>${cat}:</strong> ₹${forecasts[cat]}`;
        el.style.borderLeftColor = COLORS[cat] || COLORS['Other'];
        forecastList.appendChild(el);
    });
}

function renderGoals(goals) {
    goalsContainer.innerHTML = '';
    if (!goals || !goals.length) {
        goalsContainer.innerHTML = '<p style="color:var(--text-secondary)">No goals set yet. Start saving!</p>';
        return;
    }

    goals.forEach(goal => {
        const pct = Math.min((goal.saved_amount / goal.target_amount) * 100, 100).toFixed(1);
        const card = document.createElement('div');
        card.className = 'goal-card';
        card.innerHTML = `
            <div class="goal-header">
                <span class="goal-title">${goal.name}</span>
                <span class="goal-amount">₹${goal.saved_amount} / ₹${goal.target_amount}</span>
            </div>
            <div class="progress-bar-bg">
                <div class="progress-bar-fill" style="width: ${pct}%"></div>
            </div>
            <div class="goal-status">${pct}% Reached</div>
        `;
        goalsContainer.appendChild(card);
    });
}

function setupEventListeners() {
    // Add Expense Form
    expenseForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = expenseForm.querySelector('button');
        btn.textContent = 'Adding...';

        try {
            const res = await fetch(`${API_BASE}/add-expense`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    amount: document.getElementById('amount').value,
                    merchant: document.getElementById('merchant').value,
                    description: document.getElementById('description').value
                })
            });

            if (res.ok) {
                const data = await res.json();
                transactions.unshift(data.transaction);
                updateCharts();
                expenseForm.reset();
                btn.textContent = 'Add Transaction';
            }
        } catch (err) {
            console.error(err);
            btn.textContent = 'Error!';
            setTimeout(() => btn.textContent = 'Add Transaction', 2000);
        }
    });

    // Scan Receipt
    scanBtn.addEventListener('click', async () => {
        if (!receiptFile.files.length) {
            scanStatus.textContent = 'Please select an image first.';
            return;
        }

        scanBtn.textContent = 'Scanning...';
        scanStatus.textContent = '';
        const formData = new FormData();
        formData.append('receipt', receiptFile.files[0]);

        try {
            const res = await fetch(`${API_BASE}/scan-receipt`, { method: 'POST', body: formData });
            const data = await res.json();

            if (data.success) {
                document.getElementById('amount').value = data.extracted_data.amount || '';
                document.getElementById('merchant').value = data.extracted_data.merchant || '';
                scanStatus.textContent = 'Parsed successfully!';
                scanStatus.style.color = 'var(--success)';
            } else {
                scanStatus.textContent = 'Extraction failed.';
            }
        } catch (err) {
            scanStatus.textContent = 'Error occurred.';
        }
        scanBtn.textContent = 'Auto-Fill from Receipt';
    });

    // Chatbot functionality
    chatToggle.addEventListener('click', () => {
        chatWindow.classList.toggle('hidden');
    });

    chatSend.addEventListener('click', sendChatMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendChatMessage();
    });

    // Goals Modal
    addGoalBtn.addEventListener('click', () => { goalModal.classList.remove('hidden'); });
    closeModalBtn.addEventListener('click', () => { goalModal.classList.add('hidden'); });

    saveGoalBtn.addEventListener('click', async () => {
        const name = document.getElementById('goal-name').value;
        const target = document.getElementById('goal-target').value;
        if (!name || !target) return;

        saveGoalBtn.textContent = 'Saving...';
        try {
            const res = await fetch(`${API_BASE}/goals`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, target_amount: parseFloat(target), saved_amount: 0 })
            });
            if (res.ok) {
                goalModal.classList.add('hidden');
                document.getElementById('goal-name').value = '';
                document.getElementById('goal-target').value = '';
                saveGoalBtn.textContent = 'Save Goal';
                // Refresh goals
                fetchData();
            }
        } catch (e) { console.error(e); saveGoalBtn.textContent = 'Save Goal'; }
    });
}

async function sendChatMessage() {
    const text = chatInput.value.trim();
    if (!text) return;

    appendMessage(text, 'user');
    chatInput.value = '';

    try {
        const res = await fetch(`${API_BASE}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ query: text })
        });
        if (res.ok) {
            const data = await res.json();
            appendMessage(data.reply, 'bot');
        }
    } catch (e) {
        appendMessage("Sorry, I'm offline right now.", 'bot');
    }
}

function appendMessage(text, sender) {
    const msg = document.createElement('div');
    msg.className = `message ${sender}`;
    msg.textContent = text;
    chatMessages.appendChild(msg);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}
