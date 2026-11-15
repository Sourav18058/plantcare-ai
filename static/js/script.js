
// Get HTML elements
const imageInput = document.getElementById("imageInput");
const preview = document.getElementById("preview");
const previewContainer = document.getElementById("previewContainer");
const predictBtn = document.getElementById("predictBtn");
const loading = document.getElementById("loading");
const result = document.getElementById("result");

const disease = document.getElementById("disease");
const confidence = document.getElementById("confidence");
const topPredictions = document.getElementById("topPredictions");

const status = document.getElementById("status");
const description = document.getElementById("description");
const actions = document.getElementById("actions");
const prevention = document.getElementById("prevention");
const confidenceFill = document.getElementById("confidenceFill");
function displayList(element, items) {
    element.innerHTML = "";

    items.forEach(function (item) {
        const li = document.createElement("li");
        li.textContent = item;
        element.appendChild(li);
    });
}

// Step 1: Preview selected image
imageInput.addEventListener("change", function () {

    const file = imageInput.files[0];

    result.style.display = "none";

    if (!file) {
        previewContainer.style.display = "none";
        return;
    }

    if (!file.type.startsWith("image/")) {
        alert("Please select a valid image.");
        imageInput.value = "";
        previewContainer.style.display = "none";
        return;
    }

    preview.src = URL.createObjectURL(file);
    previewContainer.style.display = "block";
});

// Step 2: Send image to Flask for prediction
predictBtn.addEventListener("click", async function () {

    const file = imageInput.files[0];

    if (!file) {
        alert("Please select a plant leaf image first!");
        return;
    }

    // Prepare image data
    const formData = new FormData();
    formData.append("file", file);

    // Show loading message
    loading.style.display = "block";
    result.style.display = "none";
    predictBtn.disabled = true;

    try {

        // Send image to Flask backend
        const response = await fetch("/predict", {
            method: "POST",
            body: formData
        });

        const responseText = await response.text();

        console.log("Server status:", response.status);
        console.log("Server response:", responseText);

        let data;

        try {
            data = JSON.parse(responseText);
        } catch (error) {
            throw new Error(
                "Server returned an invalid response. HTTP Status: "
                + response.status
                + ". Response: "
                + (responseText || "Empty response")
            );
        }

        if (!response.ok) {
            throw new Error(data.error || "Prediction failed.");
        }

        // Display prediction result
        disease.textContent = "Disease: " + data.disease;
        confidence.textContent = "Confidence: " + data.confidence + "%";

        confidenceFill.style.width =
            Math.max(0, Math.min(100, data.confidence)) + "%";

        confidenceFill.style.background =
            data.confidence < 60 ? "#d99a35" : "#21834a";

// Display disease advice
if (data.advice) {
    status.textContent = "Status: " + data.advice.status;
    description.textContent = data.advice.description;

    displayList(actions, data.advice.actions);
    displayList(prevention, data.advice.prevention);
}

// Display other possible diseases
topPredictions.innerHTML = "";

data.top_predictions.forEach(function (item) {
    const li = document.createElement("li");

    li.textContent =
        item.disease + " - " + item.confidence + "%";

    topPredictions.appendChild(li);
});

result.style.display = "block";

    } catch (error) {

        alert("Error: " + error.message);

    } finally {

        loading.style.display = "none";
        predictBtn.disabled = false;

    }

});
