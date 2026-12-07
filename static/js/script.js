
// Customer Search Functionality
document.addEventListener("DOMContentLoaded", function () {

    const customerSearch = document.getElementById("customerSearch");

    if (customerSearch) {

        customerSearch.addEventListener("input", function () {

            const searchValue = customerSearch.value.toLowerCase().trim();

            const rows = document.querySelectorAll(".data-table tbody tr");

            rows.forEach(function (row) {

                const accountNumber = row.cells[0].textContent.toLowerCase();

                const customerName = row.cells[1].textContent.toLowerCase();

                if (accountNumber.includes(searchValue) ||
                    customerName.includes(searchValue)) {

                    row.style.display = "";

                } else {

                    row.style.display = "none";

                }

            });

        });

    }

});

// Employee Search Functionality
document.addEventListener("DOMContentLoaded", function () {

    const employeeSearch = document.getElementById("employeeSearch");

    if (employeeSearch) {

        employeeSearch.addEventListener("input", function () {

            const searchValue = employeeSearch.value.toLowerCase().trim();

            const rows = document.querySelectorAll(".data-table tbody tr");

            rows.forEach(function (row) {

                const employeeId = row.cells[0].textContent.toLowerCase();

                const employeeName = row.cells[1].textContent.toLowerCase();

                const employeeRole = row.cells[2].textContent.toLowerCase();

                if (employeeId.includes(searchValue) ||
                    employeeName.includes(searchValue) ||
                    employeeRole.includes(searchValue)) {

                    row.style.display = "";

                } else {

                    row.style.display = "none";

                }

            });

        });

    }

});

// Branch Search Functionality
document.addEventListener("DOMContentLoaded", function () {

    const branchSearch = document.getElementById("branchSearch");

    if (branchSearch) {

        branchSearch.addEventListener("input", function () {

            const searchValue = branchSearch.value.toLowerCase().trim();

            const rows = document.querySelectorAll(".data-table tbody tr");

            rows.forEach(function (row) {

                const branchId = row.cells[0].textContent.toLowerCase();

                const supervisor = row.cells[4].textContent.toLowerCase();

                if (branchId.includes(searchValue) ||
                    supervisor.includes(searchValue)) {

                    row.style.display = "";

                } else {

                    row.style.display = "none";

                }

            });

        });

    }

});

// Expandable Add Branch Form
document.addEventListener("DOMContentLoaded", function () {

    const addBranchButton =
        document.getElementById("addBranchButton");

    const addBranchForm =
        document.getElementById("addBranchForm");

    const cancelBranchButton =
        document.getElementById("cancelBranchButton");

    if (addBranchButton && addBranchForm && cancelBranchButton) {

        addBranchButton.addEventListener("click", function () {

            addBranchForm.hidden = !addBranchForm.hidden;

        });

        cancelBranchButton.addEventListener("click", function () {

            addBranchForm.hidden = true;

        });

    }
    document.getElementById("editBranchForm").hidden = true;

});

// Open Edit Branch Form
function openEditBranch(button) {

    const editForm = document.getElementById("editBranchForm");

    const addForm = document.getElementById("addBranchForm");

    // Hide the Add Branch form
    addForm.hidden = true;

    // Populate existing branch information
    document.getElementById("editBranchId").value =
        button.dataset.branchId;

    document.getElementById("editHoursOpen").value =
        button.dataset.hours;

    document.getElementById("editSupervisorId").value =
        button.dataset.supervisor;

    // Display the Edit Branch form
    editForm.hidden = false;

    editForm.scrollIntoView({ behavior: "smooth" });

}


// Close Edit Branch Form
function closeEditBranch() {

    document.getElementById("editBranchForm").hidden = true;

}

// Supervisor Search Functionality
document.addEventListener("DOMContentLoaded", function () {

    const supervisorSearch =
        document.getElementById("supervisorSearch");

    if (supervisorSearch) {

        supervisorSearch.addEventListener("input", function () {

            const searchValue =
                supervisorSearch.value.toLowerCase().trim();

            const rows =
                document.querySelectorAll(".data-table tbody tr");

            rows.forEach(function (row) {

                const supervisorId =
                    row.cells[0].textContent.toLowerCase();

                const supervisorName =
                    row.cells[1].textContent.toLowerCase();

                if (supervisorId.includes(searchValue) ||
                    supervisorName.includes(searchValue)) {

                    row.style.display = "";

                } else {

                    row.style.display = "none";

                }

            });

        });

    }

});

// Expandable Add Supervisor Form
document.addEventListener("DOMContentLoaded", function () {

    const addSupervisorButton =
        document.getElementById("addSupervisorButton");

    const addSupervisorForm =
        document.getElementById("addSupervisorForm");

    const cancelSupervisorButton =
        document.getElementById("cancelSupervisorButton");

    if (addSupervisorButton &&
        addSupervisorForm &&
        cancelSupervisorButton) {

        addSupervisorButton.addEventListener("click", function () {
            document.getElementById("editSupervisorForm").hidden = true;
            addSupervisorForm.hidden = !addSupervisorForm.hidden;
        });

        cancelSupervisorButton.addEventListener("click", function () {

            addSupervisorForm.hidden = true;

        });

    }

});

// Open Edit Supervisor Form
function openEditSupervisor(button) {

    const editForm =
        document.getElementById("editSupervisorForm");

    const addForm =
        document.getElementById("addSupervisorForm");

    // Hide the Add Supervisor form
    addForm.hidden = true;

    // Populate existing supervisor information
    document.getElementById("editSupervisorId").value =
        button.dataset.id;

    document.getElementById("editSupervisorName").value =
        button.dataset.name;

    document.getElementById("editSupervisorAge").value =
        button.dataset.age;

    // Display the Edit Supervisor form
    editForm.hidden = false;

    editForm.scrollIntoView({ behavior: "smooth" });

}


// Close Edit Supervisor Form
function closeEditSupervisor() {

    document.getElementById("editSupervisorForm").hidden = true;

}

// Wealth Manager Search Functionality
document.addEventListener("DOMContentLoaded", function () {

    const wealthManagerSearch =
        document.getElementById("wealthManagerSearch");

    if (wealthManagerSearch) {

        wealthManagerSearch.addEventListener("input", function () {

            const searchValue =
                wealthManagerSearch.value.toLowerCase().trim();

            const rows =
                document.querySelectorAll(".data-table tbody tr");

            rows.forEach(function (row) {

                const managerId =
                    row.cells[0].textContent.toLowerCase();

                const managerName =
                    row.cells[1].textContent.toLowerCase();

                const employeeId =
                    row.cells[2].textContent.toLowerCase();

                if (
                    managerId.includes(searchValue) ||
                    managerName.includes(searchValue) ||
                    employeeId.includes(searchValue)
                ) {

                    row.style.display = "";

                } else {

                    row.style.display = "none";

                }

            });

        });

    }

});

// Expandable Add Wealth Manager Form
document.addEventListener("DOMContentLoaded", function () {

    const addWealthManagerButton =
        document.getElementById("addWealthManagerButton");

    const addWealthManagerForm =
        document.getElementById("addWealthManagerForm");

    const cancelWealthManagerButton =
        document.getElementById("cancelWealthManagerButton");

    if (addWealthManagerButton &&
        addWealthManagerForm &&
        cancelWealthManagerButton) {

        addWealthManagerButton.addEventListener("click", function () {
            document.getElementById("editWealthManagerForm").hidden = true;
            
            addWealthManagerForm.hidden =
                !addWealthManagerForm.hidden;
        });

        cancelWealthManagerButton.addEventListener("click", function () {

            addWealthManagerForm.hidden = true;

        });

    }

});

// Open Edit Wealth Manager Form
function openEditWealthManager(button) {

    const editForm =
        document.getElementById("editWealthManagerForm");

    const addForm =
        document.getElementById("addWealthManagerForm");

    // Hide the Add form
    addForm.hidden = true;

    // Populate the Wealth Manager ID
    document.getElementById("editWealthManagerId").value =
        button.dataset.managerId;

    // Populate the assigned employee
    document.getElementById("editManagerEmployeeId").value =
        button.dataset.employeeId;

    // Display the Edit form
    editForm.hidden = false;

    editForm.scrollIntoView({ behavior: "smooth" });

}


// Close Edit Wealth Manager Form
function closeEditWealthManager() {

    document.getElementById("editWealthManagerForm").hidden = true;

}