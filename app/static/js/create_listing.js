/**
 * create_listing.js
 * 
 * This script handles the creation of new marketplace listings.
 * It manages:
 * - Photo upload, preview, and thumbnail selection
 * - Category dropdown population
 * - Form validation (Bootstrap style)
 * - Submitting the listing with photos to the API
 */

// ============================================================================
// DOM ELEMENT REFERENCES
// ============================================================================

const image = document.getElementById('imageResult');              // Image result container (legacy)
const input = document.getElementById('upload');                   // File input for photo uploads
const categorySelect = document.getElementById('category');        // Category dropdown select
const createListingButton = document.getElementById('create_listing');  // Submit button
const warningContainer = document.getElementById("warningContainer");   // Container for warning messages

// Array to store photo data before submission
// Each photo object contains: { url: dataURL, form_data: FormData, is_thumbnail: boolean }
let photos = [];

// ============================================================================
// WARNING/ERROR MESSAGE FUNCTIONS
// ============================================================================

/**
 * Display a warning message to the user.
 * Creates a Bootstrap alert element and adds it to the warning container.
 * 
 * @param {string} message - The warning message to display
 */
function addWarning(message) {
  const warning = document.createElement("div");
  warning.className = "alert alert-warning";
  warning.textContent = message;
  warningContainer.appendChild(warning);
}

/**
 * Clear all warning messages from the container.
 */
function clearWarning() {
  warningContainer.innerHTML = "";
}

// ============================================================================
// PHOTO UPLOAD AND PREVIEW FUNCTIONS
// ============================================================================

/**
 * Handle photo upload and preview display.
 * 
 * This function:
 * 1. Reads selected files from the file input
 * 2. Creates a preview for each image using FileReader
 * 3. Displays the preview with thumbnail selection and delete controls
 * 4. Stores photo data for later upload
 * 
 * @param {HTMLInputElement} input - The file input element containing selected files
 */
function uploadPhoto(input) {
  // Exit if no files were selected
  if (!input.files || !input.files.length) return;

  // Get the container where photo previews will be displayed
  const container = document.getElementById("photos-container");

  // Process each selected file (supports multiple file selection)
  Array.from(input.files).forEach((file, index) => {
    // Create FileReader to read the file as a data URL for preview
    const reader = new FileReader();

    // Handler called when file reading is complete
    reader.onload = function (e) {
      const dataURL = e.target.result;  // Base64 encoded image data

      // Prepare FormData for the actual upload to server
      const formData = new FormData();
      formData.append("file", file, file.name);

      // Remove "No photos" placeholder text if it exists
      const existingSpan = document.getElementById("no-photos");
      if (existingSpan) {
        existingSpan.innerText = "";
      }

      // Create wrapper container for this image preview
      const imageArea = document.createElement("div");
      imageArea.className = "image-area";

      // Create image element wrapper
      const imgWrapper = document.createElement("div");
      imgWrapper.className = "mt-4";

      // Create the actual image element for preview
      const img = document.createElement("img");
      img.src = dataURL;  // Use local data URL for instant preview
      img.alt = file.name;
      img.className = "img-fluid rounded shadow-sm mx-auto d-block";

      imgWrapper.appendChild(img);
      imageArea.appendChild(imgWrapper);

      // Create "Thumbnail" badge overlay (shown when image is selected as thumbnail)
      const badge = document.createElement("span");
      badge.className = "thumbnail-badge";
      badge.textContent = "Thumbnail";
      imageArea.appendChild(badge);

      // Create delete button for removing this photo
      const deleteButton = document.createElement("button");
      deleteButton.className = "delete-button";
      deleteButton.textContent = "X";
      imageArea.appendChild(deleteButton);

      // Handle delete button click - removes photo from preview and photos array
      deleteButton.addEventListener("click", function(event) {
        event.stopPropagation();  // Prevent triggering thumbnail selection
        container.removeChild(imageArea);
        
        // Remove from photos array
        const index = photos.findIndex(p => p.url === dataURL);
        if (index !== -1) {
          photos.splice(index, 1);
        }
        
        // Show "No photos" text if all photos are removed
        if (existingSpan && photos.length === 0) {
          existingSpan.innerText = "No photos uploaded yet";
        }
      });

      // Create radio button wrapper for thumbnail selection
      const radioWrapper = document.createElement("div");
      radioWrapper.className = "checkThumbnail mt-2";

      // Create radio button for selecting this image as thumbnail
      const radio = document.createElement("input");
      radio.type = "radio";
      radio.className = "form-check-input thumbnail-radio";
      radio.name = "is_thumbnail";  // All radios share same name for mutual exclusivity

      radioWrapper.appendChild(radio);
      imageArea.appendChild(radioWrapper);

      // Add the complete image preview block to the container
      container.appendChild(imageArea);

      // Store photo info in the photos array
      photos.push({
          url: dataURL,
          form_data: formData,
          is_thumbnail: false,
      });

      /**
       * Helper function to mark this image as the thumbnail.
       * Ensures only one image can be selected as thumbnail at a time.
       */
      function selectAsThumbnail() {
        // Step 1: Deselect all other images
        document.querySelectorAll(".image-area").forEach((area, i) => {
        area.classList.remove("thumbnail-selected");
        const r = area.querySelector(".thumbnail-radio");
        if (r) r.checked = false;
        if (photos[i]) photos[i].is_thumbnail = false;
        });

        // Step 2: Select this image as the thumbnail
        imageArea.classList.add("thumbnail-selected");
        radio.checked = true;

        // Update the photos array to mark this photo as thumbnail
        const thisIndex = photos.findIndex(p => p.url === dataURL);
        if (thisIndex !== -1) {
        photos[thisIndex].is_thumbnail = true;
        }
        console.log("Photos array after selection:", photos);
      }

      // Click anywhere on the image area to select it as thumbnail
      imageArea.addEventListener("click", selectAsThumbnail);

      // Also handle radio button changes (for keyboard accessibility)
      radio.addEventListener("change", selectAsThumbnail);
    };

    // Start reading the file as a data URL (triggers onload when complete)
    reader.readAsDataURL(file);
  });
}

// Listen for file selection changes and process new photos
input.addEventListener("change", function(){
    clearWarning();      // Clear any previous warnings
    uploadPhoto(this);   // Process the selected files
}
);

// ============================================================================
// CATEGORY LOADING
// ============================================================================

/**
 * Fetch all categories from the API and populate the category dropdown.
 * Uses the API URL defined in window.API_URLS.categories (set in template).
 */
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

// Load categories when the page is ready
document.addEventListener('DOMContentLoaded', fetchCategories);

// ============================================================================
// FORM SUBMISSION
// ============================================================================

/**
 * IIFE (Immediately Invoked Function Expression) for form handling.
 * Uses strict mode and handles form validation and submission.
 */
(() => {
  'use strict'

  // Get the listing creation form
  const form = document.getElementById('listingForm');

  // Handle form submission
  form.addEventListener('submit', async event => {
    event.preventDefault();   // Prevent default form submission
    event.stopPropagation();  // Stop event bubbling

    // Check Bootstrap form validation
    if (!form.checkValidity()) {
        form.classList.add('was-validated')
        return;  // Exit if form is invalid
    }

    form.classList.add('was-validated')

    // Collect form field values
    const title = document.getElementById('title').value;
    const categoryId = categorySelect.value;
    const description = document.getElementById('description').value;
    
    // Convert prices from dollars to cents (API expects cents)
    const priceCents = Math.round(parseFloat(document.getElementById('price').value) * 100);
    const shippingPriceCents = Math.round(parseFloat(document.getElementById('shipping_price').value) * 100);

    // Upload all photos to the server first and collect their URLs
    const uploadedPhotos = [];
    
    for (const photo of photos) {
      try {
        // Upload each photo to the server
        const response = await fetch(window.API_URLS.upload_photo, {
          method: "POST",
          body: photo.form_data,
          headers: {
            "X-User-Email": window.CURRENT_USER_EMAIL,
            // Note: Don't set Content-Type; browser sets it automatically for FormData
          },
        });

        // Handle various error responses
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

        // Get the server-generated URL for the uploaded photo
        const data = await response.json();
        uploadedPhotos.push({
          url: data.url,
          is_thumbnail: photo.is_thumbnail
        });
      } catch (error) {
        console.error("Error uploading image:", error);
        return;  // Stop submission if any upload fails
      }
    }

    // Prepare the complete listing data for API submission
    const listingData = {
      title: title,
      category_id: categoryId,
      description: description,
      price_cents: priceCents,
      shipping_cents: shippingPriceCents,
      photos: uploadedPhotos
    };

    // Submit the listing to the API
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
          window.location.href = '/profile';  // Redirect to profile page
        } else {
          alert('Error creating listing.');
        }
      });

    // Reset validation state
    form.classList.remove('was-validated');
  }, false)
})();
