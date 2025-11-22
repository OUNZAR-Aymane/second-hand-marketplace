import requests
import time
import unittest
try:
    from .utils import BaseTestCase, BASE_URL
except ImportError:
    from utils import BaseTestCase, BASE_URL

class TestCategories(BaseTestCase):

    def test_categories_list_200(self):
        print("\nTesting List Categories - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/categories")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.json(), list)

    def test_categories_create_201(self):
        print("\nTesting Create Category - Expecting 201")
        response = self._create_category()
        self.log_response(response)
        self.assertEqual(response.status_code, 201)

    def test_categories_create_401(self):
        print("\nTesting Create Category (Unauthorized) - Expecting 401")
        data = {"name": "NoAuth", "parent_id": None}
        response = requests.post(f"{BASE_URL}/api/categories", json=data)
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_categories_create_403(self):
        print("\nTesting Create Category (Forbidden) - Expecting 403")
        data = {"name": "UserAuth", "parent_id": None}
        response = requests.post(f"{BASE_URL}/api/categories", json=data, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 403)

    def test_categories_delete_204(self):
        print("\nTesting Delete Category - Expecting 204")
        # Create a category to delete
        cat_response = self._create_category()
        cat_id = cat_response.json()['id']
        response = requests.delete(f"{BASE_URL}/api/categories/{cat_id}", headers=self.admin_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 204)

    def test_categories_delete_401(self):
        print("\nTesting Delete Category (Unauthorized) - Expecting 401")
        cat_response = self._create_category()
        cat_id = cat_response.json()['id']
        response = requests.delete(f"{BASE_URL}/api/categories/{cat_id}")
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_categories_delete_403(self):
        print("\nTesting Delete Category (Forbidden) - Expecting 403")
        cat_response = self._create_category()
        cat_id = cat_response.json()['id']
        response = requests.delete(f"{BASE_URL}/api/categories/{cat_id}", headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 403)

    def test_categories_delete_404(self):
        print("\nTesting Delete Category (Not Found) - Expecting 404")
        response = requests.delete(f"{BASE_URL}/api/categories/999999", headers=self.admin_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 404)

    def test_categories_delete_409(self):
        print("\nTesting Delete Category (Conflict) - Expecting 409")
        # Create parent
        parent_response = self._create_category()
        parent_id = parent_response.json()['id']
        # Create child
        data = {"name": f"Child_{int(time.time())}", "parent_id": parent_id}
        requests.post(f"{BASE_URL}/api/categories", json=data, headers=self.admin_headers)
        
        # Try to delete parent
        response = requests.delete(f"{BASE_URL}/api/categories/{parent_id}", headers=self.admin_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 409)

if __name__ == "__main__":
    unittest.main()
