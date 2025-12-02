const data = document.getElementById('results-data');

// Extract values
const items = JSON.parse(data.dataset.items);
const page = parseInt(data.dataset.page);
const pageSize = parseInt(data.dataset.size);

/* Compute slice for this page
const start = (page - 1) * pageSize;
const end = start + pageSize;

const itemsOnPage = items.slice(start, end);*/

// Since items are already paginated server-side, we can use them directly
const itemsOnPage = items;

// Where listings go
const contentDiv = document.getElementById("content");
contentDiv.innerHTML = ""; // clear old ones

// add the listings
itemsOnPage.forEach(listing => {
    const listingDiv = document.createElement("div");
    listingDiv.className = "listing";

    // Make the entire listing clickable
    listingDiv.style.cursor = "pointer";
    listingDiv.addEventListener("click", () => {
        window.location.href = `/listing?id=${listing.id}`;
    });

    // Image
    const img = document.createElement("img");
    img.src = getThumbnail(listing);
    img.alt = listing.title;
    listingDiv.appendChild(img);

    // Titre
    const caption = document.createElement("div");
    caption.className = "listing-caption";
    const price = (listing.total_cents / 100).toFixed(2);
    caption.innerHTML = `
        <div>${listing.title}</div>
        <div>$${price}</div>
    `;
    listingDiv.appendChild(caption);

    contentDiv.appendChild(listingDiv);
});

function getThumbnail(listing) {
    if (!listing.photos || listing.photos.length === 0) {
        return null; // or a fallback placeholder
    }

    // Find the photo marked as thumbnail
    const thumb = listing.photos.find(p => p.is_thumbnail);

    // If none marked, return the first photo
    return thumb ? thumb.url : listing.photos[0].url;
}


