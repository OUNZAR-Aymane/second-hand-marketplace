const image = document.getElementById('imageResult');
const input = document.getElementById('upload');
const categorySelect = document.getElementById('category');
const createListingButton = document.getElementById('create_listing');
const warningContainer = document.getElementById("warningContainer");
let photos = [];

// Helper to create warning messages (global scope so it can be used in all handlers)
function addWarning(message) {
  const warning = document.createElement("div");
  warning.className = "alert alert-warning";
  warning.textContent = message;
  warningContainer.appendChild(warning);
}

function clearWarning() {
  warningContainer.innerHTML = "";
}

function uploadPhoto(input) {
  if (!input.files || !input.files.length) return;

  const container = document.getElementById("photos-container");

  // Turn FileList into a real array so we can forEach
  Array.from(input.files).forEach((file, index) => {
    const reader = new FileReader();

    reader.onload = function (e) {
      const dataURL = e.target.result; // keep this to use after upload

      // Prepare form data
      const formData = new FormData();
      formData.append("file", file, file.name);

      // Now create and show the image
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
        const index = photos.findIndex(p => p.url === dataURL);
        if (index !== -1) {
          photos.splice(index, 1);
        }
        if (existingSpan && photos.length === 0) {
          existingSpan.innerText = "No photos uploaded yet";
        }
      });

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

      // Store photo info
      photos.push({
          url: dataURL,
          form_data: formData,
          is_thumbnail: false,
      });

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

        const thisIndex = photos.findIndex(p => p.url === dataURL);
        if (thisIndex !== -1) {
        photos[thisIndex].is_thumbnail = true;
        }
        console.log("Photos array after selection:", photos);
      }

      // Click anywhere on the image area to select
      imageArea.addEventListener("click", selectAsThumbnail);

      // Also react if radio changes (keyboard / form interaction)
      radio.addEventListener("change", selectAsThumbnail);
    };

    // Trigger FileReader to load a data URL for the preview
    reader.readAsDataURL(file);
  });
}


input.addEventListener("change", function(){
    clearWarning();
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


(() => {
  'use strict'

  // Fetch all the forms we want to apply custom Bootstrap validation styles to
  const form = document.getElementById('listingForm');

  form.addEventListener('submit', async event => {
    event.preventDefault()
    event.stopPropagation()

    if (!form.checkValidity()) {
        form.classList.add('was-validated')
        return;
    }

    form.classList.add('was-validated')

    const title = document.getElementById('title').value;
    const categoryId = categorySelect.value;
    const description = document.getElementById('description').value;
    const priceCents = Math.round(parseFloat(document.getElementById('price').value) * 100);
    const shippingPriceCents = Math.round(parseFloat(document.getElementById('shipping_price').value) * 100);

    // Upload all photos first and collect their URLs
    const uploadedPhotos = [];
    for (const photo of photos) {
      try {
        const response = await fetch(window.API_URLS.upload_photo, {
          method: "POST",
          body: photo.form_data,
          headers: {
            "X-User-Email": window.CURRENT_USER_EMAIL,
            // Don't set Content-Type; browser will do it for FormData
          },
        });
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
        const data = await response.json();
        uploadedPhotos.push({
          url: data.url,
          is_thumbnail: photo.is_thumbnail
        });
      } catch (error) {
        console.error("Error uploading image:", error);
        return; // Stop if any upload fails
      }
    }

    const listingData = {
      title: title,
      category_id: categoryId,
      description: description,
      price_cents: priceCents,
      shipping_cents: shippingPriceCents,
      photos: uploadedPhotos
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

    form.classList.remove('was-validated');
  }, false)
})();
