async function checkRisk() {

    const disaster = document.getElementById("disaster").value;
    const location = document.getElementById("location").value;
    const severity = document.getElementById("severity").value;

    if (location.trim() === "") {
        alert("Please enter a location.");
        return;
    }

    try {

        const response = await fetch("http://127.0.0.1:8000/sahayak", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                disaster: disaster,
                location: location,
                severity: severity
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

        // Display actions
        const actionsList = document.getElementById("actions");

        actionsList.innerHTML = "";

        data.actions.forEach(function(action) {

            const li = document.createElement("li");

            li.textContent = action;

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