// ============================
// AUTO HIDE TOAST NOTIFICATION
// ============================
setTimeout(() => {

    document.querySelectorAll('.toast').forEach(toast => {

        toast.style.opacity = "0";
        toast.style.transform = "translateX(100%)";
        toast.style.transition = "0.5s";

        setTimeout(() => {
            toast.remove();
        }, 500);

    });

}, 3000);


// ============================
// TABLE SEARCH FILTER
// ============================
const searchInput = document.getElementById("searchInput");

if (searchInput) {

    searchInput.addEventListener("keyup", function () {

        let filter = this.value.toLowerCase();

        let rows = document.querySelectorAll("#dataTable tbody tr");

        rows.forEach(row => {

            let text = row.innerText.toLowerCase();

            if (text.includes(filter)) {
                row.style.display = "";
            } else {
                row.style.display = "none";
            }

        });

    });

}


// ============================
// DELETE CONFIRMATION
// ============================
document.querySelectorAll(".delete-btn").forEach(btn => {

    btn.addEventListener("click", function (e) {

        let confirmDelete = confirm(
            "Are you sure you want to delete this record?"
        );

        if (!confirmDelete) {
            e.preventDefault();
        }

    });

});