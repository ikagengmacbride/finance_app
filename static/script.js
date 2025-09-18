const userId = 1; 
const year = 2025; 

// Upload Excel file
function uploadFile() {
    const fileInput = document.getElementById('fileInput');
    if (fileInput.files.length === 0) {
        alert("Please select a file first!");
        return;
    }

    const file = fileInput.files[0];
    const formData = new FormData();
    formData.append('file', file);

    fetch(`/api/finances/upload/${userId}/${year}`, {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        if (data.error) {
            alert("Error: " + data.error);
        } else {
            alert(data.message);
            fetchData(); // Refresh table + chart after upload
        }
    })
    .catch(err => console.error("Upload failed:", err));
}

// Fetch records from backend
function fetchData() {
    fetch(`/api/finances/${userId}/${year}`)
        .then(res => res.json())
        .then(data => {
            document.getElementById('userName').innerText = data.user;
            document.getElementById('year').innerText = "Year: " + data.year;

            // Populate table
            const table = document.getElementById('dataTable');
            table.innerHTML = "<tr><th>Month</th><th>Amount</th></tr>";
            const months = [], amounts = [];
            data.records.forEach(r => {
                const row = table.insertRow();
                row.insertCell(0).innerText = r.month;
                row.insertCell(1).innerText = r.amount.toFixed(2);
                months.push(r.month);
                amounts.push(r.amount);
            });

            // Draw bar chart
            const ctx = document.getElementById('barChart').getContext('2d');
            if (window.barChartInstance) {
                window.barChartInstance.destroy();
            }
            window.barChartInstance = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: months,
                    datasets: [{
                        label: 'Amount',
                        data: amounts,
                        backgroundColor: 'rgba(54, 162, 235, 0.6)'
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: { beginAtZero: true }
                    }
                }
            });
        })
        .catch(err => console.error("Fetch failed:", err));
}

// Fetch data when page loads
window.onload = fetchData;
