let currentProjectId = null;
let revenueChart = null;

window.addEventListener('DOMContentLoaded', () => {
    initializeTheme();
    loadProjects();
});

function initializeTheme() {
    const theme = localStorage.getItem('theme') || 'dark';
    document.documentElement.setAttribute('data-theme', theme);
    document.getElementById('themeToggle').textContent = theme === 'dark' ? '☀️' : '🌙';
    document.getElementById('themeToggle').addEventListener('click', () => {
        let currentTheme = document.documentElement.getAttribute('data-theme');
        let newTheme = currentTheme === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', newTheme);
        localStorage.setItem('theme', newTheme);
        document.getElementById('themeToggle').textContent = newTheme === 'dark' ? '☀️' : '🌙';
        if (revenueChart) updateChartTheme();
    });
}

async function loadProjects() {
    try {
        const projects = await fetch('/projects/').then(res => res.json());
        const selector = document.getElementById('projectSelector');
        selector.innerHTML = '';
        if (projects.length > 0) {
            projects.forEach(p => {
                const option = document.createElement('option');
                option.value = p.id;
                option.textContent = p.project_name;
                selector.appendChild(option);
            });
            currentProjectId = projects[0].id;
            loadProjectData(currentProjectId);
        } else {
            console.log("No projects found. Please create one.");
        }
    } catch (error) {
        console.error("Failed to load projects:", error);
    }
}

async function loadProjectData(projectId) {
    if (!projectId) return;
    currentProjectId = projectId;
    await loadKPI(projectId);
    await loadOffer(projectId);
    await loadLeads(1);
    await loadSequences();
}

function openTab(evt, tabName) {
    document.querySelectorAll('.tab-content').forEach(tab => tab.style.display = 'none');
    document.querySelectorAll('.tab-link').forEach(link => link.classList.remove('active'));
    document.getElementById(tabName).style.display = 'block';
    evt.currentTarget.classList.add('active');
}

async function loadKPI(projectId) {
    try {
        const kpi = await fetch(`/projects/${projectId}/kpi`).then(res => res.json());
        document.getElementById('leadsGenerated').textContent = kpi.leadsGenerated.toLocaleString();
        document.getElementById('clientsAcquired').textContent = kpi.clientsAcquired.toLocaleString();
        document.getElementById('totalRevenue').textContent = `₹${kpi.totalRevenue.toLocaleString()}`;
        document.getElementById('clientsRemaining').textContent = kpi.clientsRemaining.toLocaleString();
        const cfaStatusEl = document.getElementById('cfaStatus');
        cfaStatusEl.textContent = kpi.clientFinancedAcquisitionStatus;
        cfaStatusEl.className = kpi.clientFinancedAcquisitionStatus === 'Positive' ? 'status-positive' : 'status-negative';
        updateChart(kpi.totalRevenue, kpi.adSpend);
    } catch (error) {
        console.error("Failed to load KPIs:", error);
    }
}

function updateChart(revenue, adSpend) {
    const ctx = document.getElementById('revenueChart').getContext('2d');
    const chartData = {
        labels: ['Revenue', 'Ad Spend'],
        datasets: [{
            label: 'Financials',
            data: [revenue, adSpend],
            backgroundColor: ['rgba(75, 192, 192, 0.6)', 'rgba(255, 99, 132, 0.6)'],
            borderColor: ['rgba(75, 192, 192, 1)', 'rgba(255, 99, 132, 1)'],
            borderWidth: 1
        }]
    };
    if (revenueChart) {
        revenueChart.data = chartData;
        revenueChart.update();
    } else {
        revenueChart = new Chart(ctx, { type: 'bar', data: chartData, options: { responsive: true, maintainAspectRatio: false, scales: { y: { beginAtZero: true } } } });
    }
    updateChartTheme();
}

function updateChartTheme() {
    if (!revenueChart) return;
    const theme = document.documentElement.getAttribute('data-theme');
    const textColor = theme === 'dark' ? '#e2e8f0' : '#0f172a';
    revenueChart.options.scales.x.ticks.color = textColor;
    revenueChart.options.scales.y.ticks.color = textColor;
    revenueChart.options.plugins.legend.labels.color = textColor;
    revenueChart.update();
}

async function loadOffer(projectId) {
    try {
        const offer = await fetch(`/projects/${projectId}/offer`).then(res => res.json());
        document.getElementById('offerName').value = offer.offer_name || '';
        document.getElementById('dreamOutcome').value = offer.dream_outcome || '';
        document.getElementById('urgency').value = offer.urgency || '';
        document.getElementById('scarcity').value = offer.scarcity || '';
        document.getElementById('guarantee').value = offer.guarantee || '';
        const valueStack = offer.value_stack_json ? JSON.parse(offer.value_stack_json) : [];
        const container = document.getElementById('valueStackContainer');
        container.innerHTML = '';
        valueStack.forEach(item => addValueStackItem(item.name, item.value));
    } catch (error) {
        console.error("Failed to load offer:", error);
    }
}

function addValueStackItem(name = '', value = '') {
    const container = document.getElementById('valueStackContainer');
    const itemDiv = document.createElement('div');
    itemDiv.className = 'value-stack-item';
    itemDiv.innerHTML = `
        <input type="text" class="bonus-name" placeholder="Bonus Name" value="${name}">
        <input type="number" class="bonus-value" placeholder="Value (₹)" value="${value}">
        <button onclick="this.parentElement.remove()">-</button>
    `;
    container.appendChild(itemDiv);
}

async function saveOffer() {
    const valueStack = [];
    document.querySelectorAll('.value-stack-item').forEach(item => {
        const name = item.querySelector('.bonus-name').value;
        const value = item.querySelector('.bonus-value').value;
        if (name && value) valueStack.push({ name, value: parseFloat(value) });
    });
    const payload = {
        offer_name: document.getElementById('offerName').value,
        dream_outcome: document.getElementById('dreamOutcome').value,
        urgency: document.getElementById('urgency').value,
        scarcity: document.getElementById('scarcity').value,
        guarantee: document.getElementById('guarantee').value,
        value_stack_json: valueStack
    };
    try {
        await fetch(`/projects/${currentProjectId}/offer`, {
            method: 'PUT',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(payload)
        });
        alert('Offer saved successfully!');
    } catch (error) {
        console.error("Failed to save offer:", error);
        alert('Error saving offer.');
    }
}

async function generateOfferFromAI() {
    const knowledgeDump = document.getElementById('knowledgeDump').value;
    if (!knowledgeDump) { alert('Please describe your expertise first.'); return; }
    document.getElementById('offerResult').innerHTML = '🤖 Generating your Grand Slam Offer...';
    try {
        const response = await fetch('/ai/generate-grand-slam-offer', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ knowledge_dump: knowledgeDump, program_price: 99999 })
        });
        const data = await response.json();
        document.getElementById('offerName').value = data.offerName;
        document.getElementById('dreamOutcome').value = data.dreamOutcome;
        document.getElementById('urgency').value = data.urgency;
        document.getElementById('scarcity').value = data.scarcity;
        document.getElementById('guarantee').value = data.guarantee;
        const container = document.getElementById('valueStackContainer');
        container.innerHTML = '';
        data.valueStack.forEach(item => addValueStackItem(item.name, item.value));
        document.getElementById('offerResult').innerHTML = '<p>✅ AI generation complete! Fields populated.</p>';
    } catch (error) {
        console.error("AI generation failed:", error);
        document.getElementById('offerResult').innerHTML = '<p>❌ Error generating offer. Check console.</p>';
    }
}

async function loadLeads(coachId) {
    const painPoints = ["General", "Income", "Savings", "Debt", "Health", "Relationships"];
    const painPointSelector = document.getElementById('leadPainPoint');
    painPointSelector.innerHTML = painPoints.map(p => `<option value="${p}">${p}</option>`).join('');
    try {
        const leads = await fetch(`/leads/coach/${coachId}`).then(res => res.json());
        const tableBody = document.getElementById('leadsTable').querySelector('tbody');
        tableBody.innerHTML = '';
        leads.forEach(lead => {
            const row = tableBody.insertRow();
            row.innerHTML = `
                <td>${lead.name}</td>
                <td>${lead.phone}</td>
                <td>${lead.pain_point}</td>
                <td>${lead.status}</td>
                <td><button onclick="triggerSequenceForLead(${lead.id})">Nurture</button></td>
            `;
        });
    } catch (error) {
        console.error("Failed to load leads:", error);
    }
}

async function addNewLead() {
    const payload = {
        coach_id: 1,
        name: document.getElementById('leadName').value,
        phone: document.getElementById('leadPhone').value,
        email: document.getElementById('leadEmail').value,
        pain_point: document.getElementById('leadPainPoint').value
    };
    if (!payload.name || !payload.phone) { alert('Name and Phone are required.'); return; }
    try {
        await fetch('/leads/', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(payload)
        });
        document.getElementById('leadName').value = '';
        document.getElementById('leadPhone').value = '';
        document.getElementById('leadEmail').value = '';
        loadLeads(1);
    } catch (error) {
        console.error("Failed to add lead:", error);
        alert('Error adding lead. Check if the phone number is unique.');
    }
}

async function generateLeadMagnetsFromAI() {
    const knowledgeDump = document.getElementById('knowledgeDump').value;
    if (!knowledgeDump) { alert('Describe your expertise first.'); return; }
    document.getElementById('leadMagnetResult').innerHTML = '🤖 Generating lead magnet ideas...';
    try {
        const response = await fetch('/ai/generate-lead-magnets', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ knowledge_dump: knowledgeDump })
        });
        const data = await response.json();
        let html = '<ul>';
        data.leadMagnets.forEach(lm => {
            html += `<li><strong>${lm.title} (${lm.type}):</strong> ${lm.description}</li>`;
        });
        html += '</ul>';
        document.getElementById('leadMagnetResult').innerHTML = html;
    } catch (error) {
        console.error("AI lead magnet generation failed:", error);
        document.getElementById('leadMagnetResult').innerHTML = '<p>❌ Error generating ideas.</p>';
    }
}

async function loadSequences() {
    /* stubbed for future implementation */
}

async function saveSequence() {
    /* stubbed for future implementation */
}

function addMessageTemplate() {
    /* stubbed for future implementation */
}

async function generateSequenceFromAI() {
    /* stubbed for future implementation */
}

async function triggerSequenceForLead(leadId) {
    try {
        const sequences = await fetch('/automation/sequences').then(res => res.json());
        if (sequences.length === 0) { alert('No sequences found. Create one first.'); return; }
        const sequenceId = sequences[0].id;
        const response = await fetch(`/automation/trigger/sequence/${sequenceId}/lead/${leadId}`, { method: 'POST' });
        const result = await response.json();
        if (response.ok) {
            alert(result.message);
            loadLeads(1);
        } else {
            alert(`Error: ${result.detail}`);
        }
    } catch (error) {
        console.error("Failed to trigger sequence:", error);
        alert('An error occurred while triggering the sequence.');
    }
}