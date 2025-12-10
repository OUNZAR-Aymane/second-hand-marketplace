/**
 * browse.js
 * 
 * This script handles the browse/search functionality for the marketplace.
 * It manages:
 * - Filter form submission and parameter building
 * - Fetching listings from the API with pagination
 * - Rendering listing cards and pagination controls
 * - URL state management for shareable search results
 */

// ============================================================================
// DOM ELEMENT REFERENCES
// ============================================================================

const form = document.getElementById('filters-form');           // Search/filter form
const content = document.getElementById('content');             // Container for listing cards
const pagination = document.getElementById('pagination');       // Pagination controls container
const resultsCount = document.getElementById('results-count');  // "Results: X listings" text
const noResults = document.getElementById('no-results');        // "No results" message element
const statusText = document.getElementById('status-text');      // Loading/error status display

// API endpoint for fetching browse results
const ENDPOINT = '/browse/results';

// ============================================================================
// UTILITY FUNCTIONS
// ============================================================================

/**
 * Format a price in cents to a Euro currency string.
 * 
 * @param {number|undefined|null} cents - Price in cents
 * @returns {string} - Formatted price (e.g., "12.50 €") or "—" if no value
 */
const formatEuro = (cents) => {
    if (cents === undefined || cents === null) return '—';
    return `${(cents / 100).toFixed(2)} €`;
};

/**
 * Build URL search parameters from the filter form.
 * Extracts form values, trims whitespace, and sets sensible defaults.
 * 
 * @returns {URLSearchParams} - Parameters ready for API request
 */
const buildParams = () => {
    const params = new URLSearchParams();
    const formData = new FormData(form);

    // Iterate through all form fields and add non-empty values to params
    formData.forEach((value, key) => {
        if (value === null || value === undefined) return;
        const trimmed = typeof value === 'string' ? value.trim() : value;
        if (trimmed !== '') params.set(key, trimmed);
    });

    // Set default sorting and pagination values if not provided
    if (!params.has('sort')) params.set('sort', 'price');      // Default: sort by price
    if (!params.has('order')) params.set('order', 'asc');      // Default: ascending order
    const pageSize = params.get('page_size');
    if (!pageSize) params.set('page_size', '12');              // Default: 12 items per page

    return params;
};

/**
 * Update the browser URL without reloading the page.
 * This allows users to share/bookmark their search results.
 * 
 * @param {URLSearchParams} params - Current search parameters
 */
const updateUrl = (params) => {
    const nextUrl = `${window.location.pathname}?${params.toString()}`;
    window.history.replaceState({}, '', nextUrl);
};

/**
 * Display a status message (e.g., "Loading..." or error messages).
 * 
 * @param {string} msg - Message to display, or empty string to clear
 */
const setStatus = (msg) => {
    statusText.textContent = msg || '';
};

// ============================================================================
// RENDERING FUNCTIONS
// ============================================================================

/**
 * Render the listings grid from API response data.
 * 
 * @param {Object} data - API response containing items array and total_items count
 */
const renderListings = (data) => {
    const { items = [], total_items = 0 } = data;

    // Update the results count text
    resultsCount.textContent = `Results: ${total_items} listings`;
    
    // Show/hide "no results" message based on whether there are items
    noResults.classList.toggle('d-none', items.length !== 0);

    // Clear existing content and render new listing cards
    content.innerHTML = '';
    items.forEach((listing) => content.appendChild(buildCard(listing)));
};

/**
 * Build a single listing card element.
 * Creates a Bootstrap card with thumbnail, title, description, prices,
 * and a "View Details" button.
 * 
 * @param {Object} listing - Listing data object
 * @returns {HTMLElement} - The card column element ready to be appended
 */
const buildCard = (listing) => {
    // Create responsive column wrapper
    const col = document.createElement('div');
    col.className = 'col-12 col-sm-6 col-md-4 col-lg-3 d-flex';

    // Find the thumbnail image (prefer is_thumbnail flag, fall back to first photo)
    const thumbCandidate = Array.isArray(listing.photos)
        ? listing.photos.find((p) => p.is_thumbnail) || listing.photos[0]
        : null;
    const thumbUrl = thumbCandidate?.url || 'https://via.placeholder.com/400x300?text=No+photo';

    // Format price values for display
    const priceText = formatEuro(listing.price_cents);
    const shippingText = listing.shipping_cents !== undefined ? formatEuro(listing.shipping_cents) : null;
    const totalText = listing.total_cents !== undefined ? formatEuro(listing.total_cents) : null;

    // Get description or empty string
    const description = listing.description || '';

    // Build the card HTML with all listing information
    // Includes a shield icon indicating buyer protection on total price
    col.innerHTML = `
        <div class="card listing-card flex-fill">
            <img src="${thumbUrl}" class="card-img-top" alt="Listing thumbnail">
            <div class="card-body">
                <h5 class="card-title d-flex align-items-start gap-2">
                    <span><strong>${listing.title || 'Untitled'}</strong></span>
                </h5>
                <p class="listing-description">${description}</p>
                <p class="text-muted small mb-0">Price: ${priceText} </p>
                ${shippingText ? `<p class="text-muted small mb-0">Shipping: ${shippingText}</p>` : ''}
                ${totalText ? `<p class="card-text mb-0">
                    Total: ${totalText} 
                    <spam class="text-muted small">
                        Incldes
                        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="currentColor" class="bi bi-shield-check" viewBox="0 0 16 16">
                            <path d="M5.338 1.59a61 61 0 0 0-2.837.856.48.48 0 0 0-.328.39c-.554 4.157.726 7.19 2.253 9.188a10.7 10.7 0 0 0 2.287 2.233c.346.244.652.42.893.533q.18.085.293.118a1 1 0 0 0 .101.025 1 1 0 0 0 .1-.025q.114-.034.294-.118c.24-.113.547-.29.893-.533a10.7 10.7 0 0 0 2.287-2.233c1.527-1.997 2.807-5.031 2.253-9.188a.48.48 0 0 0-.328-.39c-.651-.213-1.75-.56-2.837-.855C9.552 1.29 8.531 1.067 8 1.067c-.53 0-1.552.223-2.662.524zM5.072.56C6.157.265 7.31 0 8 0s1.843.265 2.928.56c1.11.3 2.229.655 2.887.87a1.54 1.54 0 0 1 1.044 1.262c.596 4.477-.787 7.795-2.465 9.99a11.8 11.8 0 0 1-2.517 2.453 7 7 0 0 1-1.048.625c-.28.132-.581.24-.829.24s-.548-.108-.829-.24a7 7 0 0 1-1.048-.625 11.8 11.8 0 0 1-2.517-2.453C1.928 10.487.545 7.169 1.141 2.692A1.54 1.54 0 0 1 2.185 1.43 63 63 0 0 1 5.072.56"/>
                            <path d="M10.854 5.146a.5.5 0 0 1 0 .708l-3 3a.5.5 0 0 1-.708 0l-1.5-1.5a.5.5 0 1 1 .708-.708L7.5 7.793l2.646-2.647a.5.5 0 0 1 .708 0"/>
                        </svg>
                    </spam>
                </p>` : ''}
            </div>
            <div class="card-footer">
                <a href="/listing?id=${listing.id}" class="btn btn-primary w-100">View Details</a>
            </div>
        </div>
    `;

    return col;
};

/**
 * Render pagination controls (Previous/Next buttons and page info).
 * 
 * @param {number} page - Current page number
 * @param {number} totalPages - Total number of pages available
 */
const renderPagination = (page, totalPages) => {
    pagination.innerHTML = '';  // Clear existing pagination
    
    // Don't show pagination if there's only one page or less
    // Don't show pagination if there's only one page or less
    if (!totalPages || totalPages <= 1) return;

    const params = buildParams();

    // Create "Previous" button
    const prevBtn = document.createElement('button');
    prevBtn.className = 'btn btn-secondary';
    prevBtn.textContent = 'Previous';
    prevBtn.disabled = page <= 1;  // Disable if on first page
    prevBtn.addEventListener('click', (e) => {
        e.preventDefault();
        fetchListings(page - 1);   // Go to previous page
    });
    pagination.appendChild(prevBtn);

    // Create page info text (e.g., "Page 2 of 5")
    const pageInfo = document.createElement('span');
    pageInfo.className = 'text-muted';
    pageInfo.textContent = `Page ${page} of ${totalPages}`;
    pagination.appendChild(pageInfo);

    // Create "Next" button
    const nextBtn = document.createElement('button');
    nextBtn.className = 'btn btn-secondary';
    nextBtn.textContent = 'Next';
    nextBtn.disabled = page >= totalPages;  // Disable if on last page
    nextBtn.addEventListener('click', (e) => {
        e.preventDefault();
        fetchListings(page + 1);            // Go to next page
    });
    pagination.appendChild(nextBtn);
};

// ============================================================================
// API INTERACTION
// ============================================================================

/**
 * Fetch listings from the API and render results.
 * Handles loading state, error handling, and URL updates.
 * 
 * @param {number} page - Page number to fetch (default: 1)
 */
const fetchListings = async (page = 1) => {
    // Build parameters and set the requested page
    const params = buildParams();
    params.set('page', String(page));

    // Show loading indicator
    setStatus('Loading...');

    try {
        // Make API request with search parameters
        const response = await fetch(`${ENDPOINT}?${params.toString()}`);
        
        // Check for HTTP errors
        if (!response.ok) throw new Error(`Request failed with ${response.status}`);
        
        // Parse JSON response
        const data = await response.json();

        // Render the results and pagination
        renderListings(data);
        renderPagination(data.page, data.total_pages);
        
        // Update URL for bookmarking/sharing
        updateUrl(params);
        
        // Clear loading status
        setStatus('');
    } catch (err) {
        // Show error message and log details
        setStatus('Unable to load listings.');
        console.error('Browse fetch error', err);
    }
};

// ============================================================================
// EVENT HANDLERS & INITIALIZATION
// ============================================================================

// Handle filter form submission - always go back to page 1 with new filters
form.addEventListener('submit', (event) => {
    event.preventDefault();  // Prevent default form submission
    fetchListings(1);        // Fetch first page with new filters
});

// Initialize: Load listings based on URL parameters (for bookmarked/shared URLs)
const initialParams = new URLSearchParams(window.location.search);
const initialPage = Number.parseInt(initialParams.get('page') || '1', 10) || 1;
fetchListings(initialPage);
