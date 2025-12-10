/**
 * profile.js
 * 
 * This script handles the user profile page functionality including:
 * - Displaying and managing user's listings
 * - Address management (CRUD operations)
 * - Credit balance and transaction history
 * - Favourite listings management
 */

// ============================================================================
// GLOBAL VARIABLES AND DOM REFERENCES
// ============================================================================

// Get user's listings data passed from the server
const listings = window.USER_LISTINGS.listings;

// DOM element references
const listingsContainer = document.getElementById("listing-container");

// Get user email from meta tag (used for API authentication)
const userEmail = document.querySelector('meta[name="user-email"]').content;

// ============================================================================
// ADDRESS MANAGEMENT FUNCTIONS
// ============================================================================

/**
 * Update the address list display with the provided addresses.
 * Dynamically creates address items with Edit and Delete buttons.
 * 
 * @param {Array} addresses - Array of address objects from the API
 * 
 * Each address object contains:
 * - id: Unique identifier
 * - line1: Primary address line
 * - line2: Secondary address line (optional)
 * - city: City name
 * - postal_code: Postal/ZIP code
 */
function updateAddressList(addresses) {
    const addressList = document.getElementById('addressList');
    const noAddressesText = document.getElementById('noAddressesText');
    
    if (addresses.length === 0) {
        // No addresses: show placeholder text
        addressList.innerHTML = '';
        noAddressesText.style.display = 'inline';
    } else {
        // Has addresses: render the list
        noAddressesText.style.display = 'none';
        
        // Create HTML for each address with Edit and Delete buttons
        // Edit button opens a modal with pre-filled address data
        addressList.innerHTML = addresses.map(addr => `
            <div class="d-flex align-items-center mb-1">
                <span class="flex-grow-1">
                    ${addr.line1}${addr.line2 ? ', ' + addr.line2 : ''}, ${addr.city}, ${addr.postal_code}
                </span>
                <button class="btn btn-sm btn-outline-primary" 
                        data-bs-toggle="modal" 
                        data-bs-target="#addressModal"
                        data-address-id="${addr.id}"
                        data-line1="${addr.line1}"
                        data-line2="${addr.line2 || ''}"
                        data-city="${addr.city}"
                        data-postal-code="${addr.postal_code}">
                    Edit
                </button>
                <button class="btn btn-sm btn-outline-danger ms-2" data-delete-address-id="${addr.id}">
                    Delete
                </button>
            </div>
        `).join('');
    }

    // Attach event listeners to all delete buttons
    const deleteButtons = addressList.querySelectorAll('button[data-delete-address-id]');
    deleteButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const addrId = btn.getAttribute('data-delete-address-id');
            deleteAddress(addrId);  // Call delete function with address ID
        });
    });
}

// ============================================================================
// CREDITS MANAGEMENT FUNCTIONS
// ============================================================================

/**
 * Update the credits transaction history display.
 * Shows a table of all credit transactions with links to related purchases.
 * 
 * @param {Array} credits - Array of credit transaction objects
 * 
 * Each credit object contains:
 * - created_at: Transaction timestamp
 * - type: Transaction type (e.g., "topup", "purchase")
 * - amount_cents: Transaction amount in cents
 * - balance_after_cents: Balance after transaction in cents
 * - related_purchase_id: Associated purchase ID (if applicable)
 */
function updateCreditsList(credits) {
    const creditsList = document.getElementById('creditsList');
    const noCreditsText = document.getElementById('noCreditsText');
    const creditsTable = document.getElementById('creditsTable');
    
    if (credits.length === 0) {
        // No transactions: hide table, show placeholder
        creditsList.innerHTML = '';
        noCreditsText.style.display = 'inline';
        creditsTable.style.display = 'none';
    } else {
        // Has transactions: show table with data
        creditsTable.style.display = 'table';
        noCreditsText.style.display = 'none';
        
        // Create table rows for each transaction
        // Convert cents to euros for display (divide by 100)
        creditsList.innerHTML = credits.map(credit => `            
            <tr>
              <td>${credit.created_at}</td>
              <td>${credit.type}</td>
              <td>${credit.amount_cents / 100} €</td>
              <td>${credit.balance_after_cents / 100} €</td>
              <td>
                ${!credit.related_purchase_id 
                    ? `<span class="text-muted">N/A</span>` 
                    : `<a href="/purchase?id=${credit.related_purchase_id}" type="button" class="btn btn-link btn-sm p-0 ms-2">View</a>`}
              </td>
            </tr>
        `).join('');
    }
}

// ============================================================================
// ADDRESS DELETE FUNCTION
// ============================================================================

/**
 * Delete an address by ID after user confirmation.
 * Updates the display after successful deletion.
 * 
 * @param {string} addressId - The ID of the address to delete
 */
async function deleteAddress(addressId) {
    // Ask for user confirmation before deleting
    if (!confirm('Are you sure you want to delete this address?')) return;
    
    // Send DELETE request to API
    const response = await fetch('/api/addresses/' + addressId, {
        method: 'DELETE',
        headers: {
            'X-User-Email': userEmail  // Authentication header
        }
    });

    if (response.ok) {
        // Success: fetch and display updated address list
        const addressesResponse = await fetch('/api/addresses', {
            headers: {
                'X-User-Email': userEmail
            }
        });
        const addresses = await addressesResponse.json();
        
        // Update the global state and re-render
        window.USER_ADDRESSES.addresses = addresses;
        updateAddressList(addresses);
    }
}

// ============================================================================
// INITIALIZATION
// ============================================================================

// Initialize address and credits displays on page load
updateAddressList(window.USER_ADDRESSES.addresses);
updateCreditsList(window.USER_CREDITS.credits);

// ============================================================================
// MODAL FORM BUTTON HANDLERS
// ============================================================================

// Get modal submit buttons
const creditsButton = document.getElementById("postCredits");
const addressButton = document.getElementById("postAddress");

// Handle credits modal submit button - triggers form validation and submission
creditsButton.addEventListener("click", function () {
    const form = document.getElementById("creditsForm");
    form.requestSubmit();  // Programmatically submit the form
});

// Handle address modal submit button - triggers form validation and submission
addressButton.addEventListener("click", function () {
    const form = document.getElementById("addressForm");
    form.requestSubmit();
});

// ============================================================================
// FORM VALIDATION AND SUBMISSION
// ============================================================================

/**
 * IIFE for form handling with Bootstrap validation.
 * Handles both credits top-up and address forms.
 */
(() => {
    'use strict'

    const creditsForm = document.getElementById('creditsForm');
    const addressForm = document.getElementById('addressForm');

    // Get all forms that need Bootstrap validation
    const forms = document.querySelectorAll('.needs-validation')

    // Attach submit handler to each form
    Array.from(forms).forEach(form => {
        form.addEventListener('submit', async event => {
            event.preventDefault()   // Prevent default form submission
            event.stopPropagation()  // Stop event bubbling

            // Check Bootstrap form validation
            if (!form.checkValidity()) {
                form.classList.add('was-validated')
                return;  // Exit if form is invalid
            }

            form.classList.add('was-validated')

            // ================================================================
            // CREDITS FORM SUBMISSION
            // ================================================================
            if (form === creditsForm) {
                // Send credit top-up request
                // Convert input value from euros to cents
                const response = await fetch('/api/credits/topup', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-User-Email': userEmail
                    },
                    body: JSON.stringify({
                        amount_cents: Math.round(parseFloat(document.getElementById('creditAmount').value || "0") * 100)
                    })
                });

                if (response.ok) {
                    // Success: fetch updated credits and refresh display
                    const creditsResponse = await fetch ('/api/credits/ledger', {
                        headers: {
                            'X-User-Email': userEmail
                        }
                    });

                    // Get the updated balance from the response
                    const creditsResponseData = await creditsResponse.json();
                    
                    // Update credit balance display
                    const creditBalanceElement = document.getElementById('creditBalance');
                    creditBalanceElement.innerHTML = '<strong>Current credit balance:</strong> ' + (creditsResponseData.balance_cents / 100) + ' €';
                    
                    // Update transaction history
                    const credits = creditsResponseData.txns;
                    
                    // Update the credits display
                    window.USER_CREDITS.credits = credits;
                    updateCreditsList(credits);
                    
                }
            }

            // ================================================================
            // ADDRESS FORM SUBMISSION (Create or Update)
            // ================================================================
            if (form === addressForm) {
                // Check if editing existing address or creating new one
                const addressId = document.getElementById("postAddress").dataset.addressId;
                
                // Build address payload from form fields
                const payload = {
                    line1: document.getElementById('addressLine1').value,
                    line2: document.getElementById('addressLine2').value,
                    city: document.getElementById('city').value,
                    postal_code: document.getElementById('postalCode').value
                };

                let response;
                
                if (addressId) {
                    // UPDATE existing address (PUT request)
                    response = await fetch('/api/addresses/' + addressId, {
                        method: 'PUT',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-User-Email': userEmail
                        },
                        body: JSON.stringify(payload)
                    });
                } else {
                    // CREATE new address (POST request)
                    response = await fetch('/api/addresses', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-User-Email': userEmail
                        },
                        body: JSON.stringify(payload)
                    });
                }

                if (response.ok) {
                    // Success: fetch and display updated address list
                    const addressesResponse = await fetch('/api/addresses', {
                        headers: {
                            'X-User-Email': userEmail
                        }
                    });
                    const addresses = await addressesResponse.json();
                    
                    // Update global state and re-render
                    window.USER_ADDRESSES.addresses = addresses;
                    updateAddressList(addresses);
                }
            }

            // Close the modal and reset form after successful submission
            const modalEl = form.closest('.modal');
            const modal = bootstrap.Modal.getInstance(modalEl) || new bootstrap.Modal(modalEl);
            modal.hide();
            form.reset();
            form.classList.remove('was-validated');
        }, false)
    })
})();

// ============================================================================
// FAVOURITE LISTINGS MANAGEMENT
// ============================================================================

// Container for favourite listings display
const favouriteListingsContainer = document.getElementById("favourite-listing-container");

// Get all favourite toggle buttons on the profile page
const favToggles = document.querySelectorAll('.favourite-toggle');

// Attach handlers to each favourite toggle
favToggles.forEach(toggle => {
    const listingId = toggle.getAttribute('data-id');
    
    toggle.addEventListener('click', async function() {
        // On profile page, we only handle removing favourites (delete action)
        if (toggle.classList.contains('delete-favourite')) {
            // Send DELETE request to remove from favourites
            response = await fetch(`/api/listings/favourites/${listingId}`, {
                method: 'DELETE',
                headers: {
                    'X-User-Email': userEmail
                },
            });

            if (response.ok) {
                // Success: remove the listing card from the display
                // Find the parent column element and remove it
                favouriteListingsContainer.removeChild(toggle.closest('.col-12'));
            } else {
                alert('Failed to remove from favourites');
            }
        }
    });
});
