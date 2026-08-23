const API_BASE = window.location.origin;

const form = document.getElementById("riskForm");
const submitBtn = document.getElementById("submitBtn");
const resultPanel = document.getElementById("result");
const needle = document.getElementById("needle");
const riskBadge = document.getElementById("riskBadge");
const resultLocation = document.getElementById("resultLocation");
const reasonEl = document.getElementById("reason");
const actionsEl = document.getElementById("actions");
const errorText = document.getElementById("errorText");

const NEEDLE_ANGLE = {
    low: -60,
    medium: 0,
    high: 60,
};

function setState(state) {
    resultPanel.dataset.state = state;
}

function getField(id) {
    const el = document.getElementById(id);
    el.classList.remove("invalid");
    return el;
}

function validate() {
    const location = getField("location");
    const rainfall = getField("rainfall");
    const waterLevel = getField("waterLevel");

    let valid = true;

    if (!location.value.trim()) {
        location.classList.add("invalid");
        valid = false;
    }
    if (rainfall.value === "" || Number(rainfall.value) < 0 || isNaN(Number(rainfall.value))) {
        rainfall.classList.add("invalid");
        valid = false;
    }
    if (waterLevel.value === "" || Number(waterLevel.value) < 0 || isNaN(Number(waterLevel.value))) {
        waterLevel.classList.add("invalid");
        valid = false;
    }

    return valid;
}

function renderResult(data) {
    const riskLevel = (data.risk_level || "medium").toLowerCase();
    const angle = NEEDLE_ANGLE[riskLevel] ?? 0;

    needle.style.transform = `rotate(${angle}deg)`;

    riskBadge.textContent = data.risk_level || "Unknown";
    riskBadge.className = `risk-badge risk-${riskLevel}`;

    resultLocation.textContent = data.location || "—";
    reasonEl.textContent = data.reason || "No reason provided.";

    actionsEl.innerHTML = "";
    (data.actions || []).forEach((action, i) => {
        const li = document.createElement("li");
        li.style.animationDelay = `${i * 90}ms`;

        const actionText = document.createElement("span");
        actionText.textContent = action.action;
        li.appendChild(actionText);

        if (action.source) {
            const src = document.createElement("span");
            src.className = "action-source";
            src.textContent = `— ${action.source}${action.page ? `, p.${action.page}` : ""}`;
            li.appendChild(src);
        }

        actionsEl.appendChild(li);
    });

    setState("done");
}

async function checkRisk(event) {
    event.preventDefault();

    if (!validate()) return;

    const location = document.getElementById("location").value.trim();
    const rainfall = Number(document.getElementById("rainfall").value);
    const waterLevel = Number(document.getElementById("waterLevel").value);

    submitBtn.disabled = true;
    setState("loading");

    try {
        const response = await fetch(`${API_BASE}/sahayak`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                location: location,
                rainfall_mm: rainfall,
                water_level_m: waterLevel,
                disaster: "flood",
            }),
        });

        if (!response.ok) {
            throw new Error(`Server responded with ${response.status}`);
        }

        const data = await response.json();
        renderResult(data);
    } catch (err) {
        errorText.textContent = "Couldn't reach Sahayak's server. Confirm the backend is running and try again.";
        setState("error");
        console.error("Sahayak request failed:", err);
    } finally {
        submitBtn.disabled = false;
    }
}

form.addEventListener("submit", checkRisk);