/**
 * listing_page.js
 * 
 * This script handles the listing detail page functionality including:
 * - Photo gallery with main image and thumbnail navigation
 * - Purchase flow with address selection
 * - Listing deletion by owner
 * - Listing editing with form validation
 */

// ============================================================================
// INITIALIZATION - Wait for DOM to be ready
// ============================================================================

document.addEventListener("DOMContentLoaded", () => {
    // Get listing context data passed from the server-side template
    const ctx = window.LISTING_CONTEXT || {};
    const photos = ctx.photos || [];

    // ========================================================================
    // PHOTO GALLERY SETUP
    // ========================================================================

    // Get the main photo display element
    const mainPhoto = document.getElementById("main-photo");
    
    // Get all thumbnail images
    const thumbs = document.querySelectorAll(".all-photos");
    
    // Find the designated thumbnail (or use first photo as default)
    const thumbCandidate = photos.find((p) => p.is_thumbnail) || photos[0];
    
    // Get the address dropdown for shipping selection
    const addressSelect = document.getElementById("address-select");

    // Set the initial main photo to the thumbnail
    if (mainPhoto && thumbCandidate) {
        mainPhoto.src = thumbCandidate.url;
    }

    // Add click handlers to all thumbnails - clicking changes the main photo
    thumbs.forEach((img) => {
        img.addEventListener("click", () => {
            if (mainPhoto) mainPhoto.src = img.src;
        });
    });

    // ========================================================================
    // PURCHASE FUNCTIONALITY
    // ========================================================================

    const purchaseBtn = document.querySelector(".purchase-button");
    
    if (purchaseBtn) {
        purchaseBtn.addEventListener("click", async () => {
            // Get required data from button's data attributes
            const listingId = purchaseBtn.dataset.id;
            const addressId = addressSelect.value;
            const userEmail = purchaseBtn.dataset.email;

            // Validate that an address is selected
            if (!addressId) {
                alert("Select or add a shipping address in your profile before purchasing.");
                return;
            }

            try {
                // Send purchase request to API
                const res = await fetch(`/api/purchases`, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-User-Email": userEmail,  // User authentication
                    },
                    body: JSON.stringify({ 
                        listing_id: listingId, 
                        address_id: addressId 
                    }),
                });

                if (res.ok) {
                    // Success: redirect to purchase confirmation page
                    const data = await res.json();
                    window.location.href = `/purchase?id=${data.id}`;
                } else {
                    // Handle error response
                    let msg = "Purchase failed.";
                    try {
                        const data = await res.json();
                        if (data.error) msg = data.error;
                    } catch (_) {}
                    alert(msg);
                }
            } catch (err) {
                // Handle network errors
                console.error("Purchase error:", err);
                alert("Network error while purchasing.");
            }
        });
    }

    // ========================================================================
    // DELETE LISTING FUNCTIONALITY
    // ========================================================================

    const deleteBtn = document.querySelector(".delete-button");
    
    if (deleteBtn) {
        deleteBtn.addEventListener("click", async () => {
            const listingId = deleteBtn.dataset.id;
            const userEmail = deleteBtn.dataset.email;

            // Confirm deletion with user
            if (!confirm("Are you sure you want to delete this listing?")) return;

            try {
                // Send delete request to API
                const res = await fetch(`/api/listings/${listingId}`, {
                    method: "DELETE",
                    headers: {
                        "X-User-Email": userEmail,
                    },
                });

                if (res.status === 204) {
                    // Success (204 No Content): redirect to profile
                    window.location.href = "/profile";
                } else {
                    // Handle error response
                    let msg = "Delete failed.";
                    try {
                        const data = await res.json();
                        if (data.error) msg = data.error;
                    } catch (_) {}
                    alert(msg);
                }
            } catch (err) {
                // Handle network errors
                console.error("Delete error:", err);
                alert("Network error while deleting.");
            }
        });
    }

    // ========================================================================
    // EDIT LISTING FUNCTIONALITY
    // ========================================================================

/**
 * IIFE for edit form handling.
 * Uses strict mode for better error catching.
 */
(() => {
    'use strict';

    const editForm = document.getElementById("edit-listing-form");

    // Only set up if edit form exists (owner viewing their own listing)
    if (editForm) {
        // Get form input elements
        const titleInput = document.getElementById("listing-title");
        const descInput = document.getElementById("listing-description");
        const priceInput = document.getElementById("listing-price");
        const shippingInput = document.getElementById("listing-shipping");
        const categoryInput = document.getElementById("listing-category");
        const message = document.getElementById("edit-message");

        // Handle edit form submission
        editForm.addEventListener("submit", async (e) => {
            e.preventDefault();  // Prevent default form submission

            // Check Bootstrap form validation
            if (!editForm.checkValidity()) {
                editForm.classList.add('was-validated')
                return;
            }
            
            editForm.classList.add('was-validated')

            // Build the update payload
            // Convert prices from display format (dollars) to cents
            const payload = {
                title: titleInput.value.trim(),
                description: descInput.value.trim(),
                price_cents: Math.round(parseFloat(priceInput.value || "0") * 100),
                shipping_cents: Math.round(parseFloat(shippingInput.value || "0") * 100),
                category_id: Number(categoryInput.value),
                photos: photos.map((p, idx) => ({
                    url: p.url,
                    is_thumbnail: p.is_thumbnail || idx === 0,  // Default first photo as thumbnail
                })),
            };

            // Validate required fields
            if (!payload.title || Number.isNaN(payload.price_cents) || Number.isNaN(payload.shipping_cents)) {
                message.textContent = "Please fill all required fields.";
                message.classList.remove("text-success");
                message.classList.add("text-danger");
                return;
            }

            try {
                // Send update request to API
                const res = await fetch(`/api/listings/${ctx.id}`, {
                    method: "PUT",
                    headers: {
                        "Content-Type": "application/json",
                        "X-User-Email": ctx.currentUserEmail,
                    },
                    body: JSON.stringify(payload),
                });

                if (res.ok) {
                    // Success: show message and reload page
                    message.textContent = "Listing updated.";
                    message.classList.remove("text-danger");
                    message.classList.add("text-success");
                    setTimeout(() => window.location.reload(), 600);
                } else {
                    // Handle error response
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
                // Handle network errors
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