// -------- DETECT SPAM --------
function detectSpam() {
    let msg = document.getElementById("message").value;

    if (msg.trim() === "") {
        alert("Please enter a message!");
        return;
    }

    fetch("/predict", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ message: msg })
    })
    .then(res => res.json())
    .then(data => {
        let result = document.getElementById("result");
        result.innerText = data.result;

        // Color result
        if (data.result === "Spam") {
            result.style.color = "red";
        } else {
            result.style.color = "lightgreen";
        }
    });
}

// -------- LOAD HISTORY --------
function loadHistory() {
    fetch("/history")
    .then(res => res.json())
    .then(data => displayData(data));
}

// -------- FILTER HISTORY --------
function filterData(type) {
    fetch("/history/" + type)
    .then(res => res.json())
    .then(data => displayData(data));
}

// -------- DISPLAY HISTORY --------
function displayData(data) {
    let container = document.getElementById("historyList");
    if (!container) return;

    container.innerHTML = "";

    data.forEach((row, index) => {
        let resultClass = row[1] === "Spam" ? "spam" : "not-spam";

        container.innerHTML += `
            <div class="history-item">
                <input type="checkbox" value="${index}">
                
                <div class="history-content">
                    <div class="history-message">${row[0]}</div>
                    <div class="history-meta">
                        <span class="${resultClass}">${row[1]}</span> • ${row[2]}
                    </div>
                </div>
            </div>
        `;
    });
}

// -------- DELETE (OPTIONAL) --------
function deleteSelected() {
    alert("Delete feature needs backend support");
}