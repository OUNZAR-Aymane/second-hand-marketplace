document.addEventListener("DOMContentLoaded", () => {
    const purchaseBtn = document.querySelector(".purchase-button");
    if (!purchaseBtn) return;

    purchaseBtn.addEventListener("click", () => {
        const listingId = purchaseBtn.dataset.id;
        const addressId = purchaseBtn.dataset.address;
        const userEmail = purchaseBtn.dataset.email;

        fetch(`/api/purchases`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-User-Email": userEmail
            },
            body: JSON.stringify({
                listing_id: listingId,
                address_id: addressId
            })
        })
        .then(res => {
            if (res.ok) {
                alert("Purchase successful!");
                window.location.href = "/profile";
            } else {
                return res.json().then(data => {
                    alert("Error: " + (data.error || "Unknown error"));
                });
            }
        })
        .catch(err => {
            console.error("Purchase error:", err);
            alert("Failed to complete purchase.");
        });
    });
});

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