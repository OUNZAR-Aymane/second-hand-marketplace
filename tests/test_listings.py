import requests
import time
try:
    from .utils import BaseTestCase, BASE_URL
except ImportError:
    from utils import BaseTestCase, BASE_URL

class TestListings(BaseTestCase):

    def test_listings_create_201(self):
        print("\nTesting Create Listing - Expecting 201")
        response = self._create_listing()
        self.log_response(response)
        self.assertEqual(response.status_code, 201)

    def test_listings_create_401(self):
        print("\nTesting Create Listing (Unauthorized) - Expecting 401")
        data = {
            "title": "Test Item",
            "description": "Description",
            "price_cents": 1000,
            "shipping_cents": 500,
            "category_id": 1,
            "photos": [{"url": f"http://example.com/photo_{int(time.time())}_{int(time.perf_counter()*1000)}.jpg", "is_thumbnail": True}]
        }
        response = requests.post(f"{BASE_URL}/api/listings", json=data)
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_listings_get_200(self):
        print("\nTesting Get Listing - Expecting 200")
        listing_response = self._create_listing()
        listing_id = listing_response.json()['id']
        response = requests.get(f"{BASE_URL}/api/listings/{listing_id}")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)

    def test_listings_get_404(self):
        print("\nTesting Get Listing (Not Found) - Expecting 404")
        response = requests.get(f"{BASE_URL}/api/listings/999999")
        self.log_response(response)
        self.assertEqual(response.status_code, 404)

    def test_listings_update_200(self):
        print("\nTesting Update Listing - Expecting 200")
        listing_response = self._create_listing()
        listing_id = listing_response.json()['id']
        cat_response = self._create_category()
        cat_id = cat_response.json()['id']
        data = {
            "title": "Updated Item",
            "description": "Updated Description",
            "price_cents": 1200,
            "shipping_cents": 600,
            "category_id": cat_id,
            "photos": [{"url": f"http://example.com/photo2_{int(time.time())}_{int(time.perf_counter()*1000)}.jpg", "is_thumbnail": True}]
        }
        response = requests.put(f"{BASE_URL}/api/listings/{listing_id}", json=data, headers=self.seller_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 200)

    def test_listings_update_400(self):
        print("\nTesting Update Listing (Bad Request) - Expecting 400")
        # Missing required fields
        listing_response = self._create_listing()
        listing_id = listing_response.json()['id']
        data = {"title": "Updated Item"} # Missing other fields
        response = requests.put(f"{BASE_URL}/api/listings/{listing_id}", json=data, headers=self.seller_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 400)

    def test_listings_update_401(self):
        print("\nTesting Update Listing (Unauthorized) - Expecting 401")
        listing_response = self._create_listing()
        listing_id = listing_response.json()['id']
        data = {"title": "Updated Item"}
        response = requests.put(f"{BASE_URL}/api/listings/{listing_id}", json=data)
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_listings_update_403(self):
        print("\nTesting Update Listing (Forbidden) - Expecting 403")
        # Create listing as seller
        listing_response = self._create_listing()
        listing_id = listing_response.json()['id']
        cat_response = self._create_category()
        cat_id = cat_response.json()['id']
        data = {
            "title": "Updated Item",
            "description": "Updated Description",
            "price_cents": 1200,
            "shipping_cents": 600,
            "category_id": cat_id,
            "photos": [{"url": f"http://example.com/photo2_{int(time.time())}_{int(time.perf_counter()*1000)}.jpg", "is_thumbnail": True}]
        }
        # Try to update as user (not owner)
        response = requests.put(f"{BASE_URL}/api/listings/{listing_id}", json=data, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 403)

    def test_listings_update_404(self):
        print("\nTesting Update Listing (Not Found) - Expecting 404")
        cat_response = self._create_category()
        cat_id = cat_response.json()['id']
        data = {
            "title": "Updated Item",
            "description": "Updated Description",
            "price_cents": 1200,
            "shipping_cents": 600,
            "category_id": cat_id,
            "photos": [{"url": f"http://example.com/photo2_{int(time.time())}_{int(time.perf_counter()*1000)}.jpg", "is_thumbnail": True}]
        }
        response = requests.put(f"{BASE_URL}/api/listings/999999", json=data, headers=self.seller_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 404)

    def test_listings_delete_204(self):
        print("\nTesting Delete Listing - Expecting 204")
        listing_response = self._create_listing()
        listing_id = listing_response.json()['id']
        response = requests.delete(f"{BASE_URL}/api/listings/{listing_id}", headers=self.seller_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 204)

    def test_listings_delete_401(self):
        print("\nTesting Delete Listing (Unauthorized) - Expecting 401")
        listing_response = self._create_listing()
        listing_id = listing_response.json()['id']
        response = requests.delete(f"{BASE_URL}/api/listings/{listing_id}")
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_listings_delete_403(self):
        print("\nTesting Delete Listing (Forbidden) - Expecting 403")
        # Create listing as seller
        listing_response = self._create_listing()
        listing_id = listing_response.json()['id']
        # Try to delete as user (not owner)
        response = requests.delete(f"{BASE_URL}/api/listings/{listing_id}", headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 403)

    def test_listings_delete_404(self):
        print("\nTesting Delete Listing (Not Found) - Expecting 404")
        response = requests.delete(f"{BASE_URL}/api/listings/999999", headers=self.seller_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 404)

if __name__ == "__main__":
    import unittest
    unittest.main()
