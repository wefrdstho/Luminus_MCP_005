/**
 * 🚀 Smart Emergency Response System — FINAL STABLE FRONTEND
 */

let userLat = null;
let userLon = null;
let isProcessing = false;
let map = null;
let chartInstance = null;

const emergencyInput = document.getElementById('emergencyInput');
const sendBtn = document.getElementById('sendBtn');
const sosBtn = document.getElementById('sosBtn');
const loadingSection = document.getElementById('loadingSection');
const resultsSection = document.getElementById('resultsSection');
const statusDot = document.getElementById('statusDot');
const statusText = document.getElementById('statusText');
const locationText = document.getElementById('locationText');

document.addEventListener('DOMContentLoaded', () => {
    requestLocation();
    setupEventListeners();
});

function setupEventListeners() {
    sendBtn.addEventListener('click', handleSend);
    sosBtn.addEventListener('click', handleSOS);

    emergencyInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            handleSend();
        }
    });
}

// 📍 LOCATION
function requestLocation() {
    if (!navigator.geolocation) {
        locationText.textContent = '❌ No GPS';
        return;
    }

    navigator.geolocation.getCurrentPosition(
        (pos) => {
            userLat = pos.coords.latitude;
            userLon = pos.coords.longitude;
            locationText.textContent = '📍 Location detected';
        },
        () => {
            locationText.textContent = '⚠️ Using default location';
        }
    );
}

// 🚀 SEND
async function handleSend() {
    const input = emergencyInput.value.trim();
    if (!input || isProcessing) return;

    await processRequest('/api/analyze', {
        input,
        lat: userLat,
        lon: userLon
    });
}

// 🚨 SOS
async function handleSOS() {
    if (isProcessing) return;

    await processRequest('/api/sos', {
        lat: userLat,
        lon: userLon
    });
}

// ⚙️ CORE REQUEST (FIXED)
async function processRequest(endpoint, body) {
    isProcessing = true;
    showLoading();
    setStatus('processing', 'Processing...');

    try {
        const res = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body),
        });

        // 🔥 NEW: HTTP ERROR CHECK
        if (!res.ok) {
            throw new Error("Server error: " + res.status);
        }

        const data = await res.json();

        // 🔥 HANDLE BOTH RESPONSE TYPES
        const result = data.response || data;

        if (!result) {
            throw new Error("Invalid response");
        }

        hideLoading();
        renderResults(result);

        setStatus('ready', 'Analysis Complete');

    } catch (err) {
        console.error("🔥 ERROR:", err);

        hideLoading();
        setStatus('error', 'System Error');

        alert("Something broke: " + err.message);
    } finally {
        isProcessing = false;
    }
}

// 🧠 RENDER RESULTS
function renderResults(data) {
    resultsSection.style.display = 'block';

    // 🚨 ALERT
    const alertBanner = document.getElementById('alertBanner');
    if (data.should_alert) {
        alertBanner.style.display = 'block';
        alertBanner.innerText = data.alert_message;
    } else {
        alertBanner.style.display = 'none';
    }

    // 🔥 SEVERITY
    document.getElementById('severityBadge').innerText = data.severity || "N/A";
    document.getElementById('emergencyType').innerText = data.emergency_type || "Unknown";
    document.getElementById('severityScore').innerText = "Score: " + (data.severity_score || 0);

    // 📋 ADVICE
    document.getElementById('adviceText').innerText = data.advice || "No advice";

    const steps = document.getElementById('safetySteps');
    steps.innerHTML = "";

    (data.safety_steps || []).forEach(s => {
        const li = document.createElement('div');
        li.innerText = "• " + s;
        steps.appendChild(li);
    });

    // 🌦️ WEATHER
    const weatherCard = document.querySelector('.weather-card');

    if (data.weather_summary) {
        weatherCard.style.display = 'block';

        document.getElementById('weatherGrid').innerHTML = `
            <div>🌥️ ${data.weather_summary.description}</div>
            <div>🌡️ ${data.weather_summary.temp}°C</div>
            <div>💧 ${data.weather_summary.humidity}%</div>
            <div>🌧️ Rain: ${data.weather_summary.rain}</div>
        `;
    } else {
        weatherCard.style.display = 'none';
    }

    // 📞 HELPLINES
    const helplinesCard = document.getElementById('helplinesCard');
    const helplinesGrid = document.getElementById('helplinesGrid');

    if (data.helplines && Object.keys(data.helplines).length > 0) {
        helplinesCard.style.display = 'block';
        helplinesGrid.innerHTML = "";

        for (let key in data.helplines) {
            const div = document.createElement('div');
            div.innerText = `${key}: ${data.helplines[key]}`;
            helplinesGrid.appendChild(div);
        }
    } else {
        helplinesCard.style.display = 'none';
    }

    // 🗺️ MAP
    if (document.getElementById('map')) {
        initMap(userLat || 12.9716, userLon || 77.5946, data.emergency_type);
    }

    // 📊 CHART
    if (document.getElementById('riskChart')) {
        loadChart(data);
    }

    // 🧠 CONFIDENCE
    console.log("Confidence:", data.confidence);
}

// 🗺️ MAP
function initMap(lat, lon, msg) {
    if (map) map.remove();

    map = L.map('map').setView([lat, lon], 13);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png').addTo(map);

    L.marker([lat, lon]).addTo(map)
        .bindPopup(msg)
        .openPopup();
}

// 📊 CHART (FIXED DESTROY BUG)
function loadChart(data) {
    const ctx = document.getElementById('riskChart');

    if (chartInstance) {
        chartInstance.destroy();
    }

    chartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['Risk Score'],
            datasets: [{
                label: 'Severity',
                data: [data.severity_score || 0],
            }]
        }
    });
}

// 🔄 LOADING
function showLoading() {
    resultsSection.style.display = 'none';
    loadingSection.style.display = 'block';
}

function hideLoading() {
    loadingSection.style.display = 'none';
}

// 🔵 STATUS
function setStatus(type, text) {
    statusDot.className = 'status-dot';

    if (type === 'processing') statusDot.classList.add('processing');
    if (type === 'error') statusDot.classList.add('error');

    statusText.textContent = text;
}