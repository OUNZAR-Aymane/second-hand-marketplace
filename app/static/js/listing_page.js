document.addEventListener("DOMContentLoaded", () => {
    const ctx = window.LISTING_CONTEXT || {};
    const photos = ctx.photos || [];

    const mainPhoto = document.getElementById("main-photo");
    const thumbs = document.querySelectorAll(".all-photos");
    const thumbCandidate = photos.find((p) => p.is_thumbnail) || photos[0];
    const addressSelect = document.getElementById("address-select");

    if (mainPhoto && thumbCandidate) {
        mainPhoto.src = thumbCandidate.url;
    }
    thumbs.forEach((img) => {
        img.addEventListener("click", () => {
            if (mainPhoto) mainPhoto.src = img.src;
        });
    });

    const purchaseBtn = document.querySelector(".purchase-button");
    if (purchaseBtn) {
        purchaseBtn.addEventListener("click", async () => {
            const listingId = purchaseBtn.dataset.id;
            const addressId = addressSelect.value;
            const userEmail = purchaseBtn.dataset.email;

            if (!addressId) {
                alert("Select or add a shipping address in your profile before purchasing.");
                return;
            }

            try {
                const res = await fetch(`/api/purchases`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-User-Email": userEmail,
                    },
                    body: JSON.stringify({ listing_id: listingId, address_id: addressId }),
                });

                if (res.ok) {
                    const data = await res.json();
                    window.location.href = `/purchase?id=${data.id}`;
                } else {
                    let msg = "Purchase failed.";
                    try {
                        const data = await res.json();
                        if (data.error) msg = data.error;
                    } catch (_) {}
                    alert(msg);
                }
            } catch (err) {
                console.error("Purchase error:", err);
                alert("Network error while purchasing.");
            }
        });
    }

    const deleteBtn = document.querySelector(".delete-button");
    if (deleteBtn) {
        deleteBtn.addEventListener("click", async () => {
            const listingId = deleteBtn.dataset.id;
            const userEmail = deleteBtn.dataset.email;

            if (!confirm("Are you sure you want to delete this listing?")) return;

            try {
                const res = await fetch(`/api/listings/${listingId}`, {
                    method: "DELETE",
                    headers: {
                        "X-User-Email": userEmail,
                    },
                });

                if (res.status === 204) {
                    window.location.href = "/profile";
                } else {
                    let msg = "Delete failed.";
                    try {
                        const data = await res.json();
                        if (data.error) msg = data.error;
                    } catch (_) {}
                    alert(msg);
                }
            } catch (err) {
                console.error("Delete error:", err);
                alert("Network error while deleting.");
            }
        });
    }


(() => {
    'use strict';

    const editForm = document.getElementById("edit-listing-form");

    if (editForm) {
        const titleInput = document.getElementById("listing-title");
        const descInput = document.getElementById("listing-description");
        const priceInput = document.getElementById("listing-price");
        const shippingInput = document.getElementById("listing-shipping");
        const categoryInput = document.getElementById("listing-category");
        const message = document.getElementById("edit-message");

        editForm.addEventListener("submit", async (e) => {
            e.preventDefault();

            if (!editForm.checkValidity()) {
                editForm.classList.add('was-validated')
                return;
            }
            
            editForm.classList.add('was-validated')

            const payload = {
                title: titleInput.value.trim(),
                description: descInput.value.trim(),
                price_cents: Math.round(parseFloat(priceInput.value || "0") * 100),
                shipping_cents: Math.round(parseFloat(shippingInput.value || "0") * 100),
                category_id: Number(categoryInput.value),
                photos: photos.map((p, idx) => ({
                    url: p.url,
                    is_thumbnail: p.is_thumbnail || idx === 0,
                })),
            };

            if (!payload.title || Number.isNaN(payload.price_cents) || Number.isNaN(payload.shipping_cents)) {
                message.textContent = "Please fill all required fields.";
                message.classList.remove("text-success");
                message.classList.add("text-danger");
                return;
            }

            try {
                const res = await fetch(`/api/listings/${ctx.id}`, {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json",
                        "X-User-Email": ctx.currentUserEmail,
                    },
                    body: JSON.stringify(payload),
                });

                if (res.ok) {
                    message.textContent = "Listing updated.";
                    message.classList.remove("text-danger");
                    message.classList.add("text-success");
                    setTimeout(() => window.location.reload(), 600);
                } else {
                    let msg = "Update failed.";
                    try {
                        const data = await res.json();
                        if (data.error) msg = data.error;
                    } catch (_) {}
                    message.textContent = msg;
                    message.classList.remove("text-success");
                    message.classList.add("text-danger");
                }
            } catch (err) {
                console.error("Update error:", err);
                message.textContent = "Network error while updating.";
                message.classList.remove("text-success");
                message.classList.add("text-danger");
            }

            editForm.classList.add('was-validated')
        }, false);
    }
})();
});