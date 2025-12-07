const form = document.getElementById('filters-form');
const content = document.getElementById('content');
const pagination = document.getElementById('pagination');
const resultsCount = document.getElementById('results-count');
const noResults = document.getElementById('no-results');
const statusText = document.getElementById('status-text');

const ENDPOINT = '/browse/results';

const formatEuro = (cents) => {
    if (cents === undefined || cents === null) return '—';
    return `${(cents / 100).toFixed(2)} €`;
};

const buildParams = () => {
    const params = new URLSearchParams();
    const formData = new FormData(form);

    formData.forEach((value, key) => {
        if (value === null || value === undefined) return;
        const trimmed = typeof value === 'string' ? value.trim() : value;
        if (trimmed !== '') params.set(key, trimmed);
    });

    // Sensible defaults
    if (!params.has('sort')) params.set('sort', 'price');
    if (!params.has('order')) params.set('order', 'asc');
    const pageSize = params.get('page_size');
    if (!pageSize) params.set('page_size', '12');

    return params;
};

const updateUrl = (params) => {
    const nextUrl = `${window.location.pathname}?${params.toString()}`;
    window.history.replaceState({}, '', nextUrl);
};

const setStatus = (msg) => {
    statusText.textContent = msg || '';
};

const renderListings = (data) => {
    const { items = [], total_items = 0 } = data;

    resultsCount.textContent = `Results: ${total_items} listings`;
    noResults.classList.toggle('d-none', items.length !== 0);

    content.innerHTML = '';
    items.forEach((listing) => content.appendChild(buildCard(listing)));
};

const buildCard = (listing) => {
    const col = document.createElement('div');
    col.className = 'col-12 col-sm-6 col-md-4 col-lg-3 d-flex';

    const thumbCandidate = Array.isArray(listing.photos)
        ? listing.photos.find((p) => p.is_thumbnail) || listing.photos[0]
        : null;
    const thumbUrl = thumbCandidate?.url || 'https://via.placeholder.com/400x300?text=No+photo';

    const priceText = formatEuro(listing.price_cents);
    const shippingText = listing.shipping_cents !== undefined ? formatEuro(listing.shipping_cents) : null;
    const totalText = listing.total_cents !== undefined ? formatEuro(listing.total_cents) : null;

    const description = listing.description || '';

    col.innerHTML = `
        <div class="card listing-card flex-fill">
            <img src="${thumbUrl}" class="card-img-top" alt="Listing thumbnail">
            <div class="card-body">
                <h5 class="card-title d-flex align-items-start gap-2">
                    <span>${listing.title || 'Untitled'}</span>
                </h5>
                <p class="listing-description">${description}</p>
                <p class="card-text mb-0"><strong>Price:</strong> ${priceText}</p>
                ${shippingText ? `<p class="text-muted small mb-0">Shipping: ${shippingText}</p>` : ''}
            </div>
            <div class="card-footer">
                <a href="/listing?id=${listing.id}" class="btn btn-primary w-100">View Details</a>
            </div>
        </div>
    `;

    return col;
};

const renderPagination = (page, totalPages) => {
    pagination.innerHTML = '';
    if (!totalPages || totalPages <= 1) return;

    const params = buildParams();

    const prevBtn = document.createElement('button');
    prevBtn.className = 'btn btn-secondary';
    prevBtn.textContent = 'Previous';
    prevBtn.disabled = page <= 1;
    prevBtn.addEventListener('click', (e) => {
        e.preventDefault();
        fetchListings(page - 1);
    });
    pagination.appendChild(prevBtn);

    const pageInfo = document.createElement('span');
    pageInfo.className = 'text-muted';
    pageInfo.textContent = `Page ${page} of ${totalPages}`;
    pagination.appendChild(pageInfo);

    const nextBtn = document.createElement('button');
    nextBtn.className = 'btn btn-secondary';
    nextBtn.textContent = 'Next';
    nextBtn.disabled = page >= totalPages;
    nextBtn.addEventListener('click', (e) => {
        e.preventDefault();
        fetchListings(page + 1);
    });
    pagination.appendChild(nextBtn);
};

const fetchListings = async (page = 1) => {
    const params = buildParams();
    params.set('page', String(page));

    setStatus('Loading...');

    try {
        const response = await fetch(`${ENDPOINT}?${params.toString()}`);
        if (!response.ok) throw new Error(`Request failed with ${response.status}`);
        const data = await response.json();

        renderListings(data);
        renderPagination(data.page, data.total_pages);
        updateUrl(params);
        setStatus('');
    } catch (err) {
        setStatus('Unable to load listings.');
        console.error('Browse fetch error', err);
    }
};

form.addEventListener('submit', (event) => {
    event.preventDefault();
    fetchListings(1);
});

// Kick off initial load using any query parameters already in the URL
const initialParams = new URLSearchParams(window.location.search);
const initialPage = Number.parseInt(initialParams.get('page') || '1', 10) || 1;
fetchListings(initialPage);
