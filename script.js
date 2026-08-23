async function checkRisk() {

    const location = document.getElementById("location").value;
    const rainfall = document.getElementById("rainfall").value;
    const waterLevel = document.getElementById("waterLevel").value;

    if (location.trim() === "") {
        alert("Please enter a location.");
        return;
    }

    if (rainfall === "" || waterLevel === "") {
        alert("Please enter both rainfall and water level.");
        return;
    }

    try {

        const response = await fetch("http://127.0.0.1:8000/sahayak", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                location: location,
                rainfall_mm: parseFloat(rainfall),
                water_level_m: parseFloat(waterLevel),
                disaster: "flood"
            })
        });

        if (!response.ok) {
            throw new Error("API request failed");
        }

        const data = await response.json();

        // Show result section
        document.getElementById("result").classList.remove("hidden");

        // Display risk
        document.getElementById("risk").textContent =
            "Risk Level: " + data.risk_level;

        // Display location
        document.getElementById("resultLocation").textContent =
            data.location;

        // Display reason
        document.getElementById("reason").textContent =
            data.reason;

        // Display actions (each is an object with a source citation)
        const actionsList = document.getElementById("actions");

        actionsList.innerHTML = "";

        data.actions.forEach(function(action) {

            const li = document.createElement("li");

            const actionText = document.createElement("span");
            actionText.textContent = action.action;

            const citation = document.createElement("span");
            citation.className = "citation";
            citation.textContent = ` (Source: ${action.source}, p.${action.page})`;

            li.appendChild(actionText);
            li.appendChild(citation);
            actionsList.appendChild(li);

        });

    } catch (error) {

        console.error(error);

        alert(
            "Unable to connect to Sahayak API. " +
            "Please make sure the FastAPI server is running."
        );
    }
}