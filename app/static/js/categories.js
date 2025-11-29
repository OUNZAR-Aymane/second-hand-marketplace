fetch("http://localhost:5000/api/categories_with_listings")
    .then(res => res.json())
    .then(data => {

        const container = document.getElementById("content");

        data.forEach(cat => {

            // Création du bloc catégorie
            const catBlock = document.createElement("div");
            catBlock.className = "category-block";

            // Titre de la catégorie
            const title = document.createElement("div");
            title.className = "category-title";
            title.textContent = cat.name;
            catBlock.appendChild(title);

            // Listings
            cat.listings.forEach(listing => {
                const listingDiv = document.createElement("div");
                listingDiv.className = "listing";

                // Make the entire listing clickable
                listingDiv.style.cursor = "pointer";
                listingDiv.addEventListener("click", () => {
                    window.location.href = `/api/listing?id=${listing.id}`;
                });

                // Image
                const img = document.createElement("img");
                img.src = listing.thumbnail_url || "/static/img/sample.jpg"; // si photo ne passe pas
                img.alt = listing.title;
                listingDiv.appendChild(img);

                // Titre
                const caption = document.createElement("div");
                caption.className = "listing-caption";
                caption.textContent = listing.title;
                listingDiv.appendChild(caption);

                catBlock.appendChild(listingDiv);
            });

            container.appendChild(catBlock);
        });
    })
    .catch(err => console.error("Erreur API:", err));
