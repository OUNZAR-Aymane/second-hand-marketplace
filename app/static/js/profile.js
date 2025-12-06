const listings = window.USER_LISTINGS.listings;
const listingsContainer = document.getElementById("listing-container");

Array.from(listings).forEach(listing => {

    const col = document.createElement("div");
    col.className = "col-12 col-sm-6 col-md-4 col-lg-3 d-flex";

    const listingDiv = document.createElement("div");
    listingDiv.className = "card listing-card";
    const img = document.createElement("img");
    img.className = "card-img-top";

    const thumbnailPhoto = listing.photos.find(photo => photo.is_thumbnail);
    img.src = thumbnailPhoto.url;
    img.alt = "Listing Image";
    listingDiv.appendChild(img);
    
    const cardBody = document.createElement("div");
    cardBody.className = "card-body";
    const title = document.createElement("h5");
    title.className = "card-title";
    title.textContent = listing.title;
    cardBody.appendChild(title);

    const description = document.createElement("p");
    description.textContent = listing.description;
    description.className = "listing-description";
    const cardFooter = document.createElement("div");
    cardFooter.className = "card-footer";
    const viewButton = document.createElement("a");
    viewButton.className = "btn btn-primary";
    viewButton.href = `/listing?id=${listing.id}`;
    viewButton.textContent = "Details";

    cardFooter.appendChild(description);
    cardFooter.appendChild(viewButton);
    listingDiv.appendChild(cardBody);
    listingDiv.appendChild(cardFooter);
    col.appendChild(listingDiv);
    listingsContainer.appendChild(col);
    });
