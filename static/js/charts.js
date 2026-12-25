
// ==========================================
// NEXORA - Existing Order Analytics
// ==========================================

const monthlyDataElement = document.getElementById("monthly-data");

const monthlyData = JSON.parse(
    monthlyDataElement.dataset.monthly
);


// NEXORA - Revenue Overview

const revenueCanvas = document.getElementById("revenueChart");

new Chart(revenueCanvas, {
    type: "line",

    data: {
        labels: monthlyData.map(item => item.month),

        datasets: [{
            label: "Monthly Revenue",

            data: monthlyData.map(item => item.revenue),

            borderColor: "#C47C51",
            backgroundColor: "rgba(196, 124, 81, 0.1)",

            borderWidth: 2,
            fill: true,
            tension: 0.3
        }]
    },

    options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false
    }
});


// NEXORA - Order Trends

const ordersCanvas = document.getElementById("ordersChart");

new Chart(ordersCanvas, {

    type: "bar",

    data: {
        labels: monthlyData.map(item => item.month),

        datasets: [{
            label: "Monthly Orders",

            data: monthlyData.map(item => item.orders),

            backgroundColor: "#C47C51",
            borderRadius: 5,

            barThickness: 25
        }]
    },

    options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false
    }

});


// ==========================================
// NEXORA - Imported Sales Analytics
// ==========================================

const importedDataElement = document.getElementById(
    "imported-monthly-data"
);

const importedMonthlyData = JSON.parse(
    importedDataElement.dataset.monthly
);


// NEXORA - Imported Revenue Trends

const importedRevenueCanvas = document.getElementById(
    "importedRevenueChart"
);

new Chart(importedRevenueCanvas, {

    type: "line",

    data: {
        labels: importedMonthlyData.map(item => item.month),

        datasets: [{
            label: "Imported Monthly Revenue",

            data: importedMonthlyData.map(item => item.revenue),

            borderColor: "#C47C51",
            backgroundColor: "rgba(196, 124, 81, 0.1)",

            borderWidth: 2,
            fill: true,
            tension: 0.3
        }]
    },

    options: {
        responsive: true,
        maintainAspectRatio: false,
        animation: false
    }

});
