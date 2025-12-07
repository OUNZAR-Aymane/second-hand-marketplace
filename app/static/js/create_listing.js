const image = document.getElementById('imageResult');
const input = document.getElementById('upload');
const categorySelect = document.getElementById('category');
const createListingButton = document.getElementById('create_listing');
let photos = [];

function uploadPhoto(input) {
  if (!input.files || !input.files.length) return;

  const container = document.getElementById("photos-container");
  const warningContainer = document.getElementById("warningContainer");

  // Helper to create warning messages
  function addWarning(message) {
    const warning = document.createElement("div");
    warning.className = "alert alert-warning";
    warning.textContent = message;
    warningContainer.appendChild(warning);
  }

  // Turn FileList into a real array so we can forEach
  Array.from(input.files).forEach((file, index) => {
    const reader = new FileReader();

    reader.onload = function (e) {
      const dataURL = e.target.result; // keep this to use after upload

      const formData = new FormData();
      formData.append("file", file, file.name);

      fetch(window.API_URLS.upload_photo, {
        method: "POST",
        body: formData,
        headers: {
          "X-User-Email": window.CURRENT_USER_EMAIL,
          // Don't set Content-Type; browser will do it for FormData
        },
      })
        .then((response) => {
          if (!response.ok) {
            if (response.status === 413) {
              addWarning(
                "File is too large. Please upload a file smaller than 5MB."
              );
            } else if (response.status === 415) {
              addWarning(
                "Unsupported file type. Please upload a valid image file (JPEG, PNG, WEBP)."
              );
            } else if (response.status === 400) {
              addWarning("Bad request. Please select a valid file.");
            } else {
              addWarning("Error uploading image.");
            }
            throw new Error("Upload failed with status " + response.status);
          }
          return response.json();
        })
        .then((data) => {
          // Only runs if upload was successful → now create and show the image
            const existingSpan = document.getElementById("no-photos");
            if (existingSpan) {
                existingSpan.innerText = "";
           }
          // Create a wrapper for this single image
          const imageArea = document.createElement("div");
          imageArea.className = "image-area";

          // Image part
          const imgWrapper = document.createElement("div");
          imgWrapper.className = "mt-4";

          const img = document.createElement("img");
          img.src = dataURL; // local preview
          img.alt = file.name;
          img.className = "img-fluid rounded shadow-sm mx-auto d-block";

          imgWrapper.appendChild(img);
          imageArea.appendChild(imgWrapper);

            // "Thumbnail" badge overlay
            const badge = document.createElement("span");
            badge.className = "thumbnail-badge";
            badge.textContent = "Thumbnail";
            imageArea.appendChild(badge);

            const deleteButton = document.createElement("button");
            deleteButton.className = "delete-button";
            deleteButton.textContent = "X";
            imageArea.appendChild(deleteButton);

    
            deleteButton.addEventListener("click", function(event) {
                event.stopPropagation(); // Prevent triggering the thumbnail selection
                container.removeChild(imageArea);
                const index = photos.findIndex(p => p.url === data.url);
                if (index !== -1) {
                    photos.splice(index, 1);
                }
                if (existingSpan && photos.length === 0) {
                    existingSpan.innerText = "No photos uploaded yet";
           }
            });

          // Checkbox part
          const radioWrapper = document.createElement("div");
          radioWrapper.className = "checkThumbnail mt-2";

          const radio = document.createElement("input");
          radio.type = "radio";
          radio.className = "form-check-input thumbnail-radio";
          radio.name = "is_thumbnail";

          radioWrapper.appendChild(radio);
          imageArea.appendChild(radioWrapper);

          // Add the whole block to the scrollable div
          container.appendChild(imageArea);
          // Store the uploaded photo info
            // Store photo info
            photos.push({
                url: data.url,
                is_thumbnail: false,
            });
            console.log("Photos array:", photos);

            // Helper to mark this image as the only selected thumbnail
            function selectAsThumbnail() {
                // 1) unselect all others
                document.querySelectorAll(".image-area").forEach((area, i) => {
                area.classList.remove("thumbnail-selected");
                const r = area.querySelector(".thumbnail-radio");
                if (r) r.checked = false;
                if (photos[i]) photos[i].is_thumbnail = false;
                });

                // 2) select this one
                imageArea.classList.add("thumbnail-selected");
                radio.checked = true;

                const thisIndex = photos.findIndex(p => p.url === data.url);
                if (thisIndex !== -1) {
                photos[thisIndex].is_thumbnail = true;
                }
                console.log("Photos array after selection:", photos);
            }

            // Click anywhere on the image area to select
            imageArea.addEventListener("click", selectAsThumbnail);

            // Also react if radio changes (keyboard / form interaction)
            radio.addEventListener("change", selectAsThumbnail);;
        })
        .catch((error) => {
          console.error("Error uploading image:", error);
        });
    };

    // Trigger FileReader to load a data URL for the preview
    reader.readAsDataURL(file);
  });
}
input.addEventListener("change", function(){
    uploadPhoto(this);
}
);

function fetchCategories() {
data = fetch(window.API_URLS.categories,{
    method: 'GET',
}).then(response => response.json()
).then(data => data.forEach(category => {
            const option = document.createElement('option');
            option.value = category.id;
            option.text = category.name;
            categorySelect.appendChild(option);
        }));
};
document.addEventListener('DOMContentLoaded', fetchCategories);


createListingButton.addEventListener("click", function(event){
    event.preventDefault();
    const title = document.getElementById('title').value;
    const categoryId = categorySelect.value;
    const description = document.getElementById('description').value;
    const priceCents = document.getElementById('price').value;
    const shippingPriceCents = document.getElementById('shipping_price').value;

    const listingData = {
        title: title,
        category_id: categoryId,
        description: description,
        price_cents: priceCents,
        shipping_cents: shippingPriceCents,
        photos: photos
    };

    fetch(window.API_URLS.post_listing, {
        method: 'POST',
        headers: {
            "X-User-Email": window.CURRENT_USER_EMAIL,
            "Content-Type": "application/json", 
        },
        body: JSON.stringify(listingData)
    }).then(response => {
        if (response.ok) {
            alert('Listing created successfully!');
            window.location.href = '/profile';
        } else {
            alert('Error creating listing.');
        }
    });
});
