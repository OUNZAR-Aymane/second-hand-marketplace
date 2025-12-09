const listings = window.USER_LISTINGS.listings;
const listingsContainer = document.getElementById("listing-container");
const userEmail = document.querySelector('meta[name="user-email"]').content;


// Function to update the address list dynamically
function updateAddressList(addresses) {
    const addressList = document.getElementById('addressList');
    const noAddressesText = document.getElementById('noAddressesText');
    
    if (addresses.length === 0) {
        addressList.innerHTML = '';
        noAddressesText.style.display = 'inline';
    } else {
        noAddressesText.style.display = 'none';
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
    // Attach event listeners to delete buttons
    const deleteButtons = addressList.querySelectorAll('button[data-delete-address-id]');
    deleteButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const addrId = btn.getAttribute('data-delete-address-id');
            deleteAddress(addrId);
        });
    });
}

function updateCreditsList(credits) {
    const creditsList = document.getElementById('creditsList');
    const noCreditsText = document.getElementById('noCreditsText');
    const creditsTable = document.getElementById('creditsTable');
    
    if (credits.length === 0) {
        creditsList.innerHTML = '';
        noCreditsText.style.display = 'inline';
        creditsTable.style.display = 'none';
    } else {
        creditsTable.style.display = 'table';
        noCreditsText.style.display = 'none';
        creditsList.innerHTML = credits.map(credit => `            
            <tr>
              <td>${credit.created_at}</td>
              <td>${credit.type}</td>
              <td>${credit.amount_cents / 100} €</td>
              <td>${credit.balance_after_cents / 100} €</td>
              <td>
                ${!credit.related_purchase_id ? `<span class="text-muted">N/A</span>` : `<a href="/purchase?id=${credit.related_purchase_id}" type="button" class="btn btn-link btn-sm p-0 ms-2">View</a>`}
              </td>
            </tr>
        `).join('');
    }
}



// Function to delete an address
async function deleteAddress(addressId) {
    if (!confirm('Are you sure you want to delete this address?')) return;
    
    const response = await fetch('/api/addresses/' + addressId, {
        method: 'DELETE',
        headers: {
            'X-User-Email': userEmail
        }
    });

    if (response.ok) {
        // Fetch updated addresses list
        const addressesResponse = await fetch('/api/addresses', {
            headers: {
                'X-User-Email': userEmail
            }
        });
        const addresses = await addressesResponse.json();
        
        // Update the addresses display
        window.USER_ADDRESSES.addresses = addresses;
        updateAddressList(addresses);
    }
}

// Initialize address list on page load
updateAddressList(window.USER_ADDRESSES.addresses);
updateCreditsList(window.USER_CREDITS.credits);

// Form submission handlers
const creditsButton = document.getElementById("postCredits");
const addressButton = document.getElementById("postAddress");

creditsButton.addEventListener("click", function () {
    const form = document.getElementById("creditsForm");
    form.requestSubmit();
});

addressButton.addEventListener("click", function () {
    const form = document.getElementById("addressForm");
    form.requestSubmit();
});

(() => {
    'use strict'

    const creditsForm = document.getElementById('creditsForm');
    const addressForm = document.getElementById('addressForm');

    const forms = document.querySelectorAll('.needs-validation')

    Array.from(forms).forEach(form => {
        form.addEventListener('submit', async event => {
            event.preventDefault()
            event.stopPropagation()

            if (!form.checkValidity()) {
                form.classList.add('was-validated')
                return;
            }

            form.classList.add('was-validated')

            if (form === creditsForm) {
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
                    
                    // 
                    const credits = creditsResponseData.txns;
                    
                    // Update the credits display
                    window.USER_CREDITS.credits = credits;
                    updateCreditsList(credits);
                    
                }
            }

            if (form === addressForm) {
                const addressId = document.getElementById("postAddress").dataset.addressId;
                const payload = {
                    line1: document.getElementById('addressLine1').value,
                    line2: document.getElementById('addressLine2').value,
                    city: document.getElementById('city').value,
                    postal_code: document.getElementById('postalCode').value
                };

                let response;
                if (addressId) {
                    response = await fetch('/api/addresses/' + addressId, {
                        method: 'PUT',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-User-Email': userEmail
                        },
                        body: JSON.stringify(payload)
                    });
                } else {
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
                    // Fetch updated addresses list
                    const addressesResponse = await fetch('/api/addresses', {
                        headers: {
                            'X-User-Email': userEmail
                        }
                    });
                    const addresses = await addressesResponse.json();
                    
                    // Update the addresses display
                    window.USER_ADDRESSES.addresses = addresses;
                    updateAddressList(addresses);
                }
            }

            const modalEl = form.closest('.modal');
            const modal = bootstrap.Modal.getInstance(modalEl) || new bootstrap.Modal(modalEl);
            modal.hide();
            form.reset();
            form.classList.remove('was-validated');
        }, false)
    })
})();

// Favourite listing toggles in profile page
const favouriteListingsContainer = document.getElementById("favourite-listing-container");
const favToggles = document.querySelectorAll('.favourite-toggle');

favToggles.forEach(toggle => {
    const listingId = toggle.getAttribute('data-id');
    toggle.addEventListener('click', async function() {
        if (toggle.classList.contains('delete-favourite')) {
            response = await fetch(`/api/listings/favourites/${listingId}`, {
                method: 'DELETE',
                headers: {
                    'X-User-Email': userEmail
                },
            })
            if (response.ok) {
                favouriteListingsContainer.removeChild(toggle.closest('.col-12'));
            } else {
                alert('Failed to remove from favourites');
            }
        }
    }
    );
});
