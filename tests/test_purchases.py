import requests
try:
    from .utils import BaseTestCase, BASE_URL
except ImportError:
    from utils import BaseTestCase, BASE_URL

class TestPurchases(BaseTestCase):

    def test_purchases_create_201(self):
        print("\nTesting Create Purchase - Expecting 201")
        response = self._create_purchase()
        self.log_response(response)
        self.assertEqual(response.status_code, 201)

    def test_purchases_create_400(self):
        print("\nTesting Create Purchase (Bad Request) - Expecting 400")
        # Insufficient credits or listing not active
        # Case 1: Listing not active (sold)
        purchase_response = self._create_purchase()
        purchase_data = purchase_response.json()
        listing_id = purchase_data['listing_id']
        
        # Try to buy again
        addr_response = self._create_address()
        addr_id = addr_response.json()['id']
        data = {"listing_id": listing_id, "address_id": addr_id}
        response = requests.post(f"{BASE_URL}/api/purchases", json=data, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 400)

    def test_purchases_create_401(self):
        print("\nTesting Create Purchase (Unauthorized) - Expecting 401")
        data = {"listing_id": 1, "address_id": 1}
        response = requests.post(f"{BASE_URL}/api/purchases", json=data)
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_purchases_create_404(self):
        print("\nTesting Create Purchase (Not Found) - Expecting 404")
        # Listing not found
        addr_response = self._create_address()
        addr_id = addr_response.json()['id']
        data = {"listing_id": 999999, "address_id": addr_id}
        response = requests.post(f"{BASE_URL}/api/purchases", json=data, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 404)

    def test_purchases_list_200(self):
        print("\nTesting List Purchases - Expecting 200")
        # Ensure we have at least one purchase
        self._create_purchase()

        # Test as buyer
        response = requests.get(f"{BASE_URL}/api/purchases", params={'role': 'buyer'}, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 200)

        # Test as seller
        response = requests.get(f"{BASE_URL}/api/purchases", params={'role': 'seller'}, headers=self.seller_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 200)

    def test_purchases_list_401(self):
        print("\nTesting List Purchases (Unauthorized) - Expecting 401")
        response = requests.get(f"{BASE_URL}/api/purchases")
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_purchases_get_200(self):
        print("\nTesting Get Purchase - Expecting 200")
        purchase_response = self._create_purchase()
        purchase_id = purchase_response.json()['id']
        response = requests.get(f"{BASE_URL}/api/purchases/{purchase_id}", headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 200)

    def test_purchases_get_401(self):
        print("\nTesting Get Purchase (Unauthorized) - Expecting 401")
        purchase_response = self._create_purchase()
        purchase_id = purchase_response.json()['id']
        response = requests.get(f"{BASE_URL}/api/purchases/{purchase_id}")
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_purchases_get_403(self):
        print("\nTesting Get Purchase (Forbidden) - Expecting 403")
        purchase_response = self._create_purchase()
        purchase_id = purchase_response.json()['id']
        # Try to access as admin (should be allowed actually per spec "admin access to deleted content is not required by tests" but usually admin can see everything. 
        # Wait, spec says: "Returns the purchase if and only if the caller is the buyer, the seller, or admin. Otherwise 403."
        # So let's try as a random third user.
        
        random_headers = {"X-User-Email": "random@example.com"}
        requests.post(f"{BASE_URL}/api/users", json={"email": "random@example.com", "password": "password"})
        
        response = requests.get(f"{BASE_URL}/api/purchases/{purchase_id}", headers=random_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 403)

    def test_purchases_get_404(self):
        print("\nTesting Get Purchase (Not Found) - Expecting 404")
        response = requests.get(f"{BASE_URL}/api/purchases/999999", headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 404)

    def test_purchases_declare_200(self):
        print("\nTesting Declare Purchase Status - Expecting 200")
        purchase_response = self._create_purchase()
        purchase_id = purchase_response.json()['id']
        data = {"status": "OK"}
        response = requests.post(f"{BASE_URL}/api/purchases/{purchase_id}/declare", json=data, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 200)

    def test_purchases_declare_401(self):
        print("\nTesting Declare Purchase Status (Unauthorized) - Expecting 401")
        purchase_response = self._create_purchase()
        purchase_id = purchase_response.json()['id']
        data = {"status": "OK"}
        response = requests.post(f"{BASE_URL}/api/purchases/{purchase_id}/declare", json=data)
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_purchases_declare_403(self):
        print("\nTesting Declare Purchase Status (Forbidden) - Expecting 403")
        purchase_response = self._create_purchase()
        purchase_id = purchase_response.json()['id']
        data = {"status": "OK"}
        # Try as seller (only buyer can declare)
        response = requests.post(f"{BASE_URL}/api/purchases/{purchase_id}/declare", json=data, headers=self.seller_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 403)

    def test_purchases_declare_404(self):
        print("\nTesting Declare Purchase Status (Not Found) - Expecting 404")
        data = {"status": "OK"}
        response = requests.post(f"{BASE_URL}/api/purchases/999999/declare", json=data, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 404)

    def test_purchases_declare_409(self):
        print("\nTesting Declare Purchase Status (Conflict) - Expecting 409")
        purchase_response = self._create_purchase()
        purchase_id = purchase_response.json()['id']
        data = {"status": "OK"}
        # First declare
        requests.post(f"{BASE_URL}/api/purchases/{purchase_id}/declare", json=data, headers=self.user_headers)
        # Second declare
        response = requests.post(f"{BASE_URL}/api/purchases/{purchase_id}/declare", json=data, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 409)

if __name__ == "__main__":
    import unittest
    unittest.main()
