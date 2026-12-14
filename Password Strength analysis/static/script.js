
let strengthChart = null;
let characterChart = null;

async function analyzePassword() {

    const password = document.getElementById("password").value;

    if (!password) {
        alert("Please enter a password");
        return;
    }

    try {

        const response = await fetch("/analyze", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                password: password
            })
        });

        const data = await response.json();

        if (!response.ok) {
            alert(data.error || "Analysis failed");
            return;
        }

        document.getElementById("strength").innerText =
            data.strength;

        document.getElementById("entropy").innerText =
            data.entropy + " bits";

        document.getElementById("score").innerText =
            data.score + "%";

        document.getElementById("length").innerText =
            data.length;

        document.getElementById("progress-bar").style.width =
            data.score + "%";

        document.getElementById("message").innerText =
            "Password analysis completed successfully.";

        updateCharts(data);

    } catch (error) {

        alert("Flask server connection failed.");

    }
}


function updateCharts(data) {

    if (strengthChart) {
        strengthChart.destroy();
    }

    if (characterChart) {
        characterChart.destroy();
    }

    let strengthColor = "#00c853";

    if (data.score <= 30) {
        strengthColor = "#f44336";
    } else if (data.score <= 55) {
        strengthColor = "#ff9800";
    } else if (data.score <= 80) {
        strengthColor = "#2196f3";
    }

    document.getElementById("progress-bar").style.background =
        strengthColor;

    // Strength Doughnut Chart

    strengthChart = new Chart(
        document.getElementById("strengthChart"),
        {
            type: "doughnut",

            data: {
                labels: ["Security Score", "Remaining"],

                datasets: [{
                    data: [
                        data.score,
                        100 - data.score
                    ],

                    backgroundColor: [
                        strengthColor,
                        "#e0e0e0"
                    ],

                    borderWidth: 1
                }]
            },

            options: {
                responsive: true,

                plugins: {
                    legend: {
                        position: "bottom"
                    }
                }
            }
        }
    );


    // Character Distribution Chart

    characterChart = new Chart(
        document.getElementById("characterChart"),
        {
            type: "bar",

            data: {
                labels: [
                    "Lowercase",
                    "Uppercase",
                    "Numbers",
                    "Symbols"
                ],

                datasets: [{
                    label: "Character Count",

                    data: [
                        data.lowercase,
                        data.uppercase,
                        data.digits,
                        data.symbols
                    ],

                    backgroundColor: [
                        "#2196f3",
                        "#9c27b0",
                        "#ff9800",
                        "#4caf50"
                    ]
                }]
            },

            options: {
                responsive: true,

                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                }
            }
        }
    );
}


// Show and Hide Password

document.getElementById("toggle").addEventListener(
    "click",
    function() {

        const password = document.getElementById("password");

        if (password.type === "password") {
            password.type = "text";
            this.innerText = "Hide";
        } else {
            password.type = "password";
            this.innerText = "Show";
        }
    }
);
