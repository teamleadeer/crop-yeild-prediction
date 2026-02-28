document.getElementById('predictionForm').addEventListener('submit', async function(e) {
    e.preventDefault();

    // Show loading
    document.getElementById('loading').style.display = 'block';
    document.getElementById('result').style.display = 'none';

    // Collect form data as JSON
    const formData = new FormData(e.target);
    const jsonData = {};
    formData.forEach((value, key) => { jsonData[key] = value; });

    // Convert numeric fields
    jsonData.temperature = parseFloat(jsonData.temperature);
    jsonData.rainfall = parseFloat(jsonData.rainfall);
    jsonData.humidity = parseFloat(jsonData.humidity);
    jsonData.fertilizer = parseFloat(jsonData.fertilizer);
    jsonData.irrigation_days = parseInt(jsonData.irrigation_days, 10);
    jsonData.pest_attack = parseInt(jsonData.pest_attack, 10);

    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(jsonData)
        });

        const data = await response.json();
        if (data.error) throw new Error(data.error);

        // Display yield
        document.getElementById('predictedYield').textContent = data.yield;

        // Display recommendations
        const recList = document.getElementById('recommendationsList');
        recList.innerHTML = '';
        data.recommendations.forEach(rec => {
            const li = document.createElement('li');
            li.textContent = rec;
            recList.appendChild(li);
        });

        // Show result, hide loading
        document.getElementById('result').style.display = 'block';
    } catch (error) {
        alert('பிழை: ' + error.message);
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
});

function resetForm() {
    document.getElementById('predictionForm').reset();
    document.getElementById('result').style.display = 'none';
    document.getElementById('loading').style.display = 'none';
}