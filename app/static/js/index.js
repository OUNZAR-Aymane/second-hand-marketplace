/**
 * index.js
 * 
 * This script populates the homepage with categories and their listings.
 * It fetches data from the API and dynamically creates category blocks,
 * each containing clickable listing cards with thumbnails.
 */

// ============================================================================
// API DATA FETCHING AND RENDERING
// ============================================================================

/**
 * Fetch categories with their listings from the API and render them.
 * 
 * API Response Structure Expected:
 * [
 *   {
 *     name: "Electronics",
 *     listings: [
 *       { id: 1, title: "Phone", thumbnail_url: "/uploads/..." },
 *       ...
 *     ]
 *   },
 *   ...
 * ]
 */
fetch("http://localhost:5000/api/categories_with_listings")
    .then(res => res.json())  // Parse JSON response
    .then(data => {
        // Get the main content container where category blocks will be added
        const container = document.getElementById("content");

        // Iterate through each category in the response
        data.forEach(cat => {
            // Create the main container for this category
            const catBlock = document.createElement("div");
            catBlock.className = "block";

            // Create and add the category title/header
            const title = document.createElement("div");
            title.className = "block-title";
            title.textContent = cat.name;
            catBlock.appendChild(title);

            // Create listing cards for each listing in this category
            cat.listings.forEach(listing => {
                // Create the listing card container
                const listingDiv = document.createElement("div");
                listingDiv.className = "listing";

                // Make the entire listing card clickable
                listingDiv.style.cursor = "pointer";
                
                // Navigate to listing detail page when clicked
                listingDiv.addEventListener("click", () => {
                    window.location.href = `/listing?id=${listing.id}`;
                });

                // Create and add the listing thumbnail image
                const img = document.createElement("img");
                img.src = listing.thumbnail_url;  // URL provided by API
                img.alt = listing.title;           // Alt text for accessibility
                listingDiv.appendChild(img);

                // Create and add the listing title caption
                const caption = document.createElement("div");
                caption.className = "listing-caption";
                caption.textContent = listing.title;
                listingDiv.appendChild(caption);

                // Add the listing card to the category block
                catBlock.appendChild(listingDiv);
            });

            // Add the complete category block to the main container
            container.appendChild(catBlock);
        });
    })
    // Handle any errors during fetch or processing
    .catch(err => console.error("Erreur API:", err));  // "Erreur API" = "API Error" in French
