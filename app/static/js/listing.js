document.addEventListener("DOMContentLoaded", () => {
    const deleteBtn = document.querySelector(".delete-button");
    if (!deleteBtn) return;

    deleteBtn.addEventListener("click", () => {
        const listingId = deleteBtn.dataset.id;
        const userEmail = deleteBtn.dataset.email;
        
        if (!confirm("Are you sure you want to delete this listing?")) return;

        fetch(`/api/listings/${listingId}`, {
            method: "DELETE",
            headers: {
                "X-User-Email": userEmail 
            }
        })
        .then(res => {
            if (res.status === 204) {
                alert("Listing deleted.");
                window.location.href = "/profile";
            } else {
                return res.json().then(data => {
                    alert("Error: " + (data.error || "Unknown error"));
                });
            }
        })
        .catch(err => {
            console.error("Delete error:", err);
            alert("Failed to delete listing.");
        });
    });
});