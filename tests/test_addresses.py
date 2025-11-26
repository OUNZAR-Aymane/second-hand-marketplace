import requests
try:
    from .utils import BaseTestCase, BASE_URL
except ImportError:
    from utils import BaseTestCase, BASE_URL

class TestAddresses(BaseTestCase):

    def test_addresses_list_200(self):
        print("\nTesting List Addresses - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/addresses", headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 200)

    def test_addresses_add_201(self):
        print("\nTesting Add Address - Expecting 201")
        response = self._create_address()
        self.log_response(response)
        self.assertEqual(response.status_code, 201)

    def test_addresses_add_401(self):
        print("\nTesting Add Address (Unauthorized) - Expecting 401")
        data = {"line1": "123 Test St", "city": "Test City", "postal_code": "12345"}
        response = requests.post(f"{BASE_URL}/api/addresses", json=data)
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_addresses_update_200(self):
        print("\nTesting Update Address - Expecting 200")
        addr_response = self._create_address()
        addr_id = addr_response.json()['id']
        data = {"line1": "456 New St", "city": "New City", "postal_code": "67890"}
        response = requests.put(f"{BASE_URL}/api/addresses/{addr_id}", json=data, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 200)

    def test_addresses_update_401(self):
        print("\nTesting Update Address (Unauthorized) - Expecting 401")
        addr_response = self._create_address()
        addr_id = addr_response.json()['id']
        data = {"line1": "456 New St", "city": "New City", "postal_code": "67890"}
        response = requests.put(f"{BASE_URL}/api/addresses/{addr_id}", json=data)
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_addresses_update_403(self):
        print("\nTesting Update Address (Forbidden) - Expecting 403")
        # Create address as user
        addr_response = self._create_address()
        addr_id = addr_response.json()['id']
        # Try to update as seller
        data = {"line1": "456 New St", "city": "New City", "postal_code": "67890"}
        response = requests.put(f"{BASE_URL}/api/addresses/{addr_id}", json=data, headers=self.seller_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 403)

    def test_addresses_update_404(self):
        print("\nTesting Update Address (Not Found) - Expecting 404")
        data = {"line1": "456 New St", "city": "New City", "postal_code": "67890"}
        response = requests.put(f"{BASE_URL}/api/addresses/999999", json=data, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 404)

    def test_addresses_delete_204(self):
        print("\nTesting Delete Address - Expecting 204")
        addr_response = self._create_address()
        addr_id = addr_response.json()['id']
        response = requests.delete(f"{BASE_URL}/api/addresses/{addr_id}", headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 204)

    def test_addresses_delete_401(self):
        print("\nTesting Delete Address (Unauthorized) - Expecting 401")
        addr_response = self._create_address()
        addr_id = addr_response.json()['id']
        response = requests.delete(f"{BASE_URL}/api/addresses/{addr_id}")
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_addresses_delete_403(self):
        print("\nTesting Delete Address (Forbidden) - Expecting 403")
        # Create address as user
        addr_response = self._create_address()
        addr_id = addr_response.json()['id']
        # Try to delete as seller
        response = requests.delete(f"{BASE_URL}/api/addresses/{addr_id}", headers=self.seller_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 403)

    def test_addresses_delete_404(self):
        print("\nTesting Delete Address (Not Found) - Expecting 404")
        response = requests.delete(f"{BASE_URL}/api/addresses/999999", headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 404)

if __name__ == "__main__":
    import unittest
    unittest.main()
