const statusElement = document.getElementById("system-status");
const personCountElement = document.getElementById("person-count");
const maxCapacityElement = document.getElementById("max-capacity");

// Force reload camera feed to bypass browser broken-image caching
const liveCamera = document.getElementById("live-camera");
if (liveCamera) {
    liveCamera.src = "/video_feed?t=" + new Date().getTime();
}
const historyTable = document.getElementById("history-table");
const alertList = document.getElementById("alert-list");
const chartCanvas = document.getElementById("trendChart");

const chartData = {
    labels: [],
    datasets: [
        {
            label: "Person Count",
            data: [],
            borderColor: "#60a5fa",
            backgroundColor: "rgba(96, 165, 250, 0.2)",
            tension: 0.3,
            fill: true,
        },
    ],
};

const trendChart = new Chart(chartCanvas, {
    type: "line",
    data: chartData,
    options: {
        responsive: true,
        plugins: {
            legend: {
                labels: { color: "#cbd5e1" }
            }
        },
        scales: {
            x: {
                ticks: { color: "#cbd5e1" },
                grid: { color: "rgba(255, 255, 255, 0.1)" },
            },
            y: {
                ticks: { color: "#cbd5e1" },
                grid: { color: "rgba(255, 255, 255, 0.1)" },
            },
        },
    },
});

async function fetchStatus() {
    try {
        const response = await fetch("/api/status");
        const data = await response.json();
        personCountElement.textContent = data.person_count;
        maxCapacityElement.textContent = data.threshold;
        statusElement.textContent = data.status.toUpperCase();
        statusElement.style.color = data.alert_active ? "#f87171" : "#4ade80";
    } catch (error) {
        console.error(error);
        statusElement.textContent = "offline";
        statusElement.style.color = "#f87171";
    }
}

async function fetchHistory() {
    try {
        const [recordsRes, alertsRes] = await Promise.all([
            fetch("/api/history"),
            fetch("/api/alerts"),
        ]);
        const [records, alerts] = await Promise.all([recordsRes.json(), alertsRes.json()]);
        historyTable.innerHTML = "";
        chartData.labels = records.slice().reverse().map((r) => new Date(r.timestamp).toLocaleTimeString());
        chartData.datasets[0].data = records.slice().reverse().map((r) => r.person_count);
        trendChart.update();

        records.forEach((record) => {
            const row = document.createElement("tr");
            row.innerHTML = `
                <td>${new Date(record.timestamp).toLocaleTimeString()}</td>
                <td>${record.person_count}</td>
                <td>${record.crowd_density}</td>
                <td>${record.alert_active ? "YES" : "NO"}</td>
            `;
            historyTable.appendChild(row);
        });

        alertList.innerHTML = "";
        alerts.forEach((alert) => {
            const card = document.createElement("div");
            card.className = `alert-card ${alert.level}`;
            card.innerHTML = `
                <strong>${new Date(alert.timestamp).toLocaleString()}</strong>
                <div>${alert.message}</div>
            `;
            alertList.appendChild(card);
        });
    } catch (error) {
        console.error(error);
    }
}

async function refresh() {
    await Promise.all([fetchStatus(), fetchHistory()]);
}

refresh();
setInterval(fetchStatus, 2000);
setInterval(fetchHistory, 5000);
