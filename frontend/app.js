const API_BASE_URL = "http://127.0.0.1:8000";

function applyRolePermissions() {

    const currentUser =
        JSON.parse(
            localStorage.getItem("logiflowUser")
        );


    if (!currentUser) {

        window.location.href =
            "login.html";

        return;
    }


    const createButton =
        document.getElementById(
            "createShipmentButton"
        );


    console.log(
        "Logged in user:",
        currentUser
    );

    console.log(
        "Create button:",
        createButton
    );


    if (
        createButton &&
        currentUser.role !== "REQUESTER"
    ) {

        createButton.style.display =
            "none";

    }

}

// =========================
// Load Dashboard
// =========================

async function loadDashboard() {

    try {

        const [performanceResponse, shipmentsResponse] =
            await Promise.all([
                fetch(`${API_BASE_URL}/performance`),
                fetch(`${API_BASE_URL}/shipments`)
            ]);

        if (!performanceResponse.ok || !shipmentsResponse.ok) {
            throw new Error("Failed to load dashboard data");
        }

        const performance = await performanceResponse.json();
        const shipments = await shipmentsResponse.json();


        // =========================
        // Update KPI Cards
        // =========================

        document.getElementById("totalShipments").textContent =
            performance.total_shipments;

        document.getElementById("deliveredShipments").textContent =
            performance.delivered_shipments;

        document.getElementById("onTimePercentage").textContent =
            `${performance.on_time_percentage}%`;

        document.getElementById("otifPercentage").textContent =
            `${performance.otif_percentage}%`;


        // =========================
        // Update Shipment Table
        // =========================

        renderShipments(shipments);

    } catch (error) {

        console.error("Dashboard error:", error);

        document.getElementById("shipmentsTable").innerHTML = `
            <tr>
                <td colspan="5">
                    Unable to load shipment data.
                </td>
            </tr>
        `;
    }
}


// =========================
// Render Shipments
// =========================

function renderShipments(shipments) {

    const tableBody =
        document.getElementById("shipmentsTable");

    if (!shipments || shipments.length === 0) {

        tableBody.innerHTML = `
            <tr>
                <td colspan="5">
                    No shipments found.
                </td>
            </tr>
        `;

        return;
    }


    // Show newest shipments first
    const recentShipments =
        [...shipments].reverse().slice(0, 5);


    tableBody.innerHTML =
        recentShipments.map(shipment => {

            const statusClass =
                getStatusClass(shipment.status);

            const statusLabel =
                formatStatus(shipment.status);

            const delivery =
                formatDate(shipment.required_delivery);


            return `
                <tr>

                    <td>
                        <strong>
                            ${shipment.reference_number}
                        </strong>
                    </td>

                    <td>
                        ${shipment.customer}
                    </td>

                    <td>
                        ${shipment.transporter || "—"}
                    </td>

                    <td>
                        <span class="status-badge ${statusClass}">
                            ${statusLabel}
                        </span>
                    </td>

                    <td>
                        ${delivery}
                    </td>

                </tr>
            `;

        }).join("");
}


// =========================
// Status Helpers
// =========================

function getStatusClass(status) {

    const classes = {

        CREATED: "status-created",

        ASSIGNED: "status-assigned",

        PICKED_UP: "status-picked",

        IN_TRANSIT: "status-transit",

        DELIVERED: "status-delivered",

        CUSTOMER_CONFIRMED: "status-confirmed",

        EXCEPTION: "status-exception"

    };

    return classes[status] || "status-created";
}


function formatStatus(status) {

    return status
        .replaceAll("_", " ")
        .toLowerCase()
        .replace(/\b\w/g, letter => letter.toUpperCase());
}


// =========================
// Date Formatting
// =========================

function formatDate(dateString) {

    if (!dateString) {
        return "—";
    }

    const date = new Date(dateString);

    return date.toLocaleDateString("en-GB", {
        day: "2-digit",
        month: "short",
        year: "numeric"
    });
}


// =========================
// Start Dashboard
// =========================

loadDashboard();
applyRolePermissions();