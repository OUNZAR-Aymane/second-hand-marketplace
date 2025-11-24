import unittest
import requests
import time
import json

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
    def _create_category(self):
        data = {"name": f"Cat_{int(time.time())}_{int(time.perf_counter()*1000)}", "parent_id": None}
        response = requests.post(f"{BASE_URL}/api/categories", json=data, headers=self.admin_headers)
        return response

    def _create_address(self):
        data = {"line1": "123 Test St", "city": "Test City", "postal_code": "12345"}
        response = requests.post(f"{BASE_URL}/api/addresses", json=data, headers=self.user_headers)
        return response

    def _create_listing(self):
        # Ensure category exists
        cat_response = self._create_category()
        if cat_response.status_code != 201:
             # Fallback if admin creation fails (shouldn't happen in normal flow)
             pass
        cat_id = cat_response.json()['id']
        data = {
            "title": "Test Item",
            "description": "Description",
            "price_cents": 1000,
            "shipping_cents": 500,
            "category_id": cat_id,
            "photos": [{"url": f"http://example.com/photo_{int(time.time())}_{int(time.perf_counter()*1000)}.jpg", "is_thumbnail": True}]
        }
        response = requests.post(f"{BASE_URL}/api/listings", json=data, headers=self.seller_headers)
        return response

    def _create_purchase(self):
        # Setup: Listing, Address, Credits
        listing_response = self._create_listing()
        listing_id = listing_response.json()['id']
        
        addr_response = self._create_address()
        addr_id = addr_response.json()['id']
        
        requests.post(f"{BASE_URL}/api/credits/topup", json={"amount_cents": 10000}, headers=self.user_headers)
        
        data = {"listing_id": listing_id, "address_id": addr_id}
        response = requests.post(f"{BASE_URL}/api/purchases", json=data, headers=self.user_headers)
        return response
