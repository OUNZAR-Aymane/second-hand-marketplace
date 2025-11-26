import unittest
import requests
import time
import json
import os
import random

# Configuration
BASE_URL = "http://localhost:5000"
ADMIN_EMAIL = "admin@imt.test"
TEST_USER_EMAIL = f"test_user_{int(time.time())}@example.com"
TEST_SELLER_EMAIL = f"test_seller_{int(time.time())}@example.com"
TEST_PASSWORD = "password123"

class BaseTestCase(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # Ensure users exist
        cls.user_headers = {"X-User-Email": TEST_USER_EMAIL}
        cls.seller_headers = {"X-User-Email": TEST_SELLER_EMAIL}
        cls.admin_headers = {"X-User-Email": ADMIN_EMAIL}
        
        # Register users (ignore 409 if they exist)
        requests.post(f"{BASE_URL}/api/users", json={"email": TEST_USER_EMAIL, "password": TEST_PASSWORD})
        requests.post(f"{BASE_URL}/api/users", json={"email": TEST_SELLER_EMAIL, "password": TEST_PASSWORD})
        # Buyer protection config setup
        data = {"ratio_percent": 5.5, "bias_cents": 200}
        requests.put(f"{BASE_URL}/api/config/buyer-protection", json=data, headers=cls.admin_headers)

    def log_response(self, response):
        try:
            print(f"\n[{response.request.method}] {response.url} - {response.status_code}")
            if response.headers.get('Content-Type', '').startswith('application/json'):
                print(json.dumps(response.json(), indent=2))
            else:
                print(response.text)
        except Exception as e:
            print(f"Error logging response: {e}")

    # Helper methods used across multiple tests
    @classmethod
    def _create_category(cls, name=None, parent_id=None):
        """Create a category and return the response. If name is not provided, generates a unique name."""
        if name is None:
            name = f"Cat_{int(time.time())}_{int(time.perf_counter()*1000)}"
        else:
            # Add timestamp to ensure uniqueness
            name = f"{name}_{int(time.time())}_{int(time.perf_counter()*1000)}"
        data = {"name": name, "parent_id": parent_id}
        response = requests.post(f"{BASE_URL}/api/categories", json=data, headers=cls.admin_headers)
        return response
    
    @classmethod
    def _create_category_id(cls, name=None, parent_id=None):
        """Create a category and return just the ID."""
        response = cls._create_category(name, parent_id)
        return response.json()['id']

    @classmethod
    def _create_address(cls, headers=None):
        if headers is None:
            headers = cls.user_headers
        data = {"line1": "123 Test St", "city": "Test City", "postal_code": "12345"}
        response = requests.post(f"{BASE_URL}/api/addresses", json=data, headers=headers)
        return response
    
    @classmethod
    def _upload_photo(cls, filename='sample.jpg', headers=None):
        # Use actual image file from photo_samples folder
        photo_path = os.path.join(os.path.dirname(__file__), 'photo_samples', filename)
        if headers is None:
            headers = cls.seller_headers
        with open(photo_path, 'rb') as f:
            files = {'file': (filename, f, cls._get_mime_type(filename))}
            response = requests.post(f"{BASE_URL}/api/photos", files=files, headers=headers)
        return response
    
    @classmethod
    def _get_mime_type(cls, filename):
        ext = filename.split('.')[-1].lower()
        mime_types = {
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png',
            'webp': 'image/webp',
            'heic': 'image/heic'
        }
        return mime_types.get(ext, 'application/octet-stream')

    @classmethod
    def _create_listing(cls, title=None, description=None, price_cents=None, shipping_cents=None, category_id=None):
        """Create a listing and return the response. If parameters not provided, uses defaults."""

        if category_id is None:
            category_id = 1
        if title is None:
            title = "Test Item"
        if description is None:
            description = "Description"
        if price_cents is None:
            price_cents = 1000
        if shipping_cents is None:
            shipping_cents = 500
        
        # Upload real photos from photo_samples folder
        photo_samples_dir = os.path.join(os.path.dirname(__file__), "photo_samples")
        available_photos = [f for f in os.listdir(photo_samples_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]

        photos = []
        if available_photos:
            # Pick a random photo
            photo_file = random.choice(available_photos)
            photo_response = cls._upload_photo(photo_file, headers=cls.seller_headers)
            
            if photo_response.status_code == 201:
                photo_data = photo_response.json()
                photos.append({"url": photo_data["url"], "is_thumbnail": True})
        
        data = {
            "title": title,
            "description": description,
            "price_cents": price_cents,
            "shipping_cents": shipping_cents,
            "category_id": category_id,
            "photos": photos
        }
        response = requests.post(f"{BASE_URL}/api/listings", json=data, headers=cls.seller_headers)
        return response
    
    @classmethod
    def _create_listing_id(cls, title=None, description=None, price_cents=None, shipping_cents=None, category_id=None):
        """Create a listing and return just the ID."""
        response = cls._create_listing(title, description, price_cents, shipping_cents, category_id)
        return response.json()['id']

    @classmethod
    def _create_purchase(cls, headers=None):
        if headers is None:
            headers = cls.user_headers
        # Setup: Listing, Address, Credits
        listing_response = cls._create_listing()
        listing_id = listing_response.json()['id']
        
        addr_response = cls._create_address(headers=headers)
        addr_id = addr_response.json()['id']
        
        requests.post(f"{BASE_URL}/api/credits/topup", json={"amount_cents": 10000}, headers=headers)
        
        data = {"listing_id": listing_id, "address_id": addr_id}
        response = requests.post(f"{BASE_URL}/api/purchases", json=data, headers=headers)
        return response
    
if __name__ == "__main__":
    test = BaseTestCase()
    test.setUpClass()
    request = test._create_listing()
    test.log_response(request)
