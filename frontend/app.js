const API_BASE_URL = "http://127.0.0.1:8000";

function applyRolePermissions() {

    const currentUser =
        JSON.parse(
            localStorage.getItem("logiflowUser")
        );


    // Not logged in
    if (!currentUser) {

        window.location.href =
            "login.html";

        return;
    }

    // =========================
    // User Dropdown Information
    // =========================

    const userMenuName =
        document.getElementById("userMenuName");

    const userMenuRole =
        document.getElementById("userMenuRole");

    if (userMenuName) {
        userMenuName.textContent =
            currentUser.name;
    }

    if (userMenuRole) {
        userMenuRole.textContent =
            formatRole(currentUser.role);
    }

    console.log(
        "Logged in user:",
        currentUser
    );


    // =========================
    // Create Shipment Button
    // REQUESTER only
    // =========================

    const createButton =
        document.getElementById(
            "createShipmentButton"
        );


    if (createButton) {

        if (currentUser.role === "REQUESTER") {

            createButton.style.display =
                "";

        } else {

            createButton.style.display =
                "none";
        }
    }


    // =========================
    // Issues Navigation
    // CUSTOMER CARE only
    // =========================

    const issuesNav =
        document.getElementById(
            "issuesNav"
        );


    if (issuesNav) {

        if (
            currentUser.role ===
            "CUSTOMER_CARE"
        ) {

            issuesNav.style.display =
                "";

        } else {

            issuesNav.style.display =
                "none";
        }
    }


    // =========================
    // Display Current User
    // =========================

    const userDisplay =
        document.getElementById(
            "currentUserDisplay"
        );


    if (userDisplay) {

        userDisplay.textContent =
            `${currentUser.name} • ${formatRole(
                currentUser.role
            )}`;
    }

}

function toggleUserMenu() {

    const menu =
        document.getElementById("userMenu");

    if (menu) {
        menu.classList.toggle("show");
    }
}

function logout() {

    localStorage.removeItem("logiflowUser");

    window.location.href = "login.html";
}

function formatRole(role) {

    if (!role) {
        return "";
    }

    return role
        .replaceAll("_", " ")
        .toLowerCase()
        .replace(
            /\b\w/g,
            letter =>
                letter.toUpperCase()
        );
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


        if (
            !performanceResponse.ok ||
            !shipmentsResponse.ok
        ) {
            throw new Error(
                "Failed to load dashboard data"
            );
        }


        const performance =
            await performanceResponse.json();

        const shipments =
            await shipmentsResponse.json();


        // =========================
        // Update KPI Cards
        // =========================

        document.getElementById(
            "totalShipments"
        ).textContent =
            performance.total_shipments;


        document.getElementById(
            "deliveredShipments"
        ).textContent =
            performance.delivered_shipments;


        document.getElementById(
            "onTimePercentage"
        ).textContent =
            `${performance.on_time_percentage}%`;


        document.getElementById(
            "otifPercentage"
        ).textContent =
            `${performance.otif_percentage}%`;


        // =========================
        // Update Shipment Table
        // =========================

        renderShipments(shipments);


    } catch (error) {

        console.error(
            "Dashboard error:",
            error
        );


        document.getElementById(
            "shipmentsTable"
        ).innerHTML = `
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
                        ${shipment.driver || "Not Assigned"}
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

        EXCEPTION: "status-exception",

        REJECTED_RETURN: "status-exception"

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
// Notifications
// =========================

function getNotifications() {

    const notifications =
        JSON.parse(
            localStorage.getItem(
                "logiflowNotifications"
            )
        ) || [];

    const now =
        new Date().getTime();

    const oneDay =
        24 * 60 * 60 * 1000;


    // Keep only notifications
    // created during the last 24 hours

    const recentNotifications =
        notifications.filter(notification => {

            const created =
                new Date(
                    notification.createdAt
                ).getTime();

            return (
                now - created
                <= oneDay
            );
        });


    // Remove expired notifications
    localStorage.setItem(
        "logiflowNotifications",
        JSON.stringify(
            recentNotifications
        )
    );


    return recentNotifications;
}


function loadNotifications() {

    const currentUser =
        JSON.parse(
            localStorage.getItem(
                "logiflowUser"
            )
        );


    if (!currentUser) {
        return;
    }


    const notifications =
        getNotifications()
            .filter(notification =>
                notification.role ===
                currentUser.role
            )
            .sort(
                (a, b) =>
                    new Date(b.createdAt)
                    -
                    new Date(a.createdAt)
            );


    const unread =
        notifications.filter(
            notification =>
                !notification.read
        ).length;


    const badge =
        document.getElementById(
            "notificationBadge"
        );


    if (badge) {

        if (unread > 0) {

            badge.textContent =
                unread > 99
                    ? "99+"
                    : unread;

            badge.style.display =
                "flex";

        } else {

            badge.style.display =
                "none";
        }
    }


    renderNotifications(
        notifications
    );
}



function renderNotifications(
    notifications
) {

    const list =
        document.getElementById(
            "notificationList"
        );


    if (!list) {
        return;
    }


    if (notifications.length === 0) {

        list.innerHTML = `
            <div class="notification-empty">
                No notifications in the last 24 hours.
            </div>
        `;

        return;
    }


    list.innerHTML =
        notifications.map(
            notification => `

                <div
                    class="notification-item
                    ${notification.read ? "" : "unread"}"
                    onclick="markNotificationRead(
                        '${notification.id}'
                    )"
                >

                    <div class="notification-message">
                        ${notification.message}
                    </div>

                    <div class="notification-time">
                        ${formatNotificationTime(
                            notification.createdAt
                        )}
                    </div>

                </div>

            `
        ).join("");
}



function toggleNotifications() {

    const panel =
        document.getElementById(
            "notificationPanel"
        );

    if (panel) {
        panel.classList.toggle(
            "show"
        );
    }
}



function markNotificationRead(id) {

    const notifications =
        getNotifications();


    const notification =
        notifications.find(
            item =>
                item.id === id
        );


    if (notification) {
        notification.read = true;
    }


    localStorage.setItem(
        "logiflowNotifications",
        JSON.stringify(
            notifications
        )
    );


    loadNotifications();
}



function markAllNotificationsRead() {

    const currentUser =
        JSON.parse(
            localStorage.getItem(
                "logiflowUser"
            )
        );


    if (!currentUser) {
        return;
    }


    const notifications =
        getNotifications();


    notifications.forEach(
        notification => {

            if (
                notification.role ===
                currentUser.role
            ) {

                notification.read =
                    true;
            }
        }
    );


    localStorage.setItem(
        "logiflowNotifications",
        JSON.stringify(
            notifications
        )
    );


    loadNotifications();
}



function formatNotificationTime(
    createdAt
) {

    const date =
        new Date(createdAt);

    return date.toLocaleString(
        "en-GB",
        {
            hour: "2-digit",
            minute: "2-digit",
            day: "2-digit",
            month: "short"
        }
    );
}

// =========================
// Start Dashboard
// =========================

loadDashboard();
applyRolePermissions();
loadNotifications();