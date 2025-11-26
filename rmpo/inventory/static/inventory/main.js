// Example small helper JavaScript

// Auto fade alerts
document.addEventListener("DOMContentLoaded", () => {
    const alerts = document.querySelectorAll(".alert");
    if (alerts.length > 0) {
        setTimeout(() => {
            alerts.forEach(alert => {
                alert.style.transition = "opacity 0.5s";
                alert.style.opacity = "0";
                setTimeout(() => alert.remove(), 500);
            });
        }, 2500);
    }
});

// Highlight low-stock rows (optional)
document.querySelectorAll("tr[data-status='low_stock']").forEach(row => {
    row.style.backgroundColor = "#fff3cd";  // Bootstrap warning yellow
});

document.querySelectorAll("tr[data-status='out_of_stock']").forEach(row => {
    row.style.backgroundColor = "#f8d7da";  // Bootstrap danger red
});
