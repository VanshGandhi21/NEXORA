// NEXORA - Revenue Overview

const revenueCanvas = document.getElementById("revenueChart");

new Chart(revenueCanvas, {
    type: "line",

    data: {
        labels: ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],

        datasets: [{
            label: "Monthly Revenue",

            data: [12000, 18000, 15000, 24000, 21000, 30000],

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
        labels: ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],

        datasets: [{
            label: "Monthly Orders",

            data: [120, 180, 150, 240, 210, 300],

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