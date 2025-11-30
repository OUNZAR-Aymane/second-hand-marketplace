const content = document.getElementById("content");
const userId = content.dataset.userId;

console.log("User ID from HTML =", userId);

fetch(`http://localhost:5000/api/listings_by_user/${userId}`)
    .then(res => res.json())
    .then(data => {
        const block = document.createElement("div");
        block.className = "block";

        // Titre
        const title = document.createElement("div");
        title.className = "block-title";
        title.textContent = "My listings";
        block.appendChild(title);

        data.forEach(listing => {
            const listingDiv = document.createElement("div");
            listingDiv.className = "listing";
            listingDiv.style.cursor = "pointer";
            listingDiv.addEventListener("click", () => {
                window.location.href = `/web/listing?id=${listing.id}`;
            });

            const img = document.createElement("img");
            img.src = listing.thumbnail_url || "/static/img/sample.jpg";
            img.alt = listing.title;
            listingDiv.appendChild(img);

            const caption = document.createElement("div");
            caption.className = "listing-caption";
            caption.textContent = listing.title;
            listingDiv.appendChild(caption);

            block.appendChild(listingDiv);
        });

        content.appendChild(block);
    })
    .catch(err => console.error("Erreur API:", err));
