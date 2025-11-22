import requests
import time
try:
    from .utils import BaseTestCase, BASE_URL, TEST_USER_EMAIL, TEST_SELLER_EMAIL
except ImportError:
    from utils import BaseTestCase, BASE_URL, TEST_USER_EMAIL, TEST_SELLER_EMAIL

class TestUsers(BaseTestCase):

    def test_users_register_201(self):
        print("\nTesting Register User - Expecting 201")
        new_email = f"new_user_{int(time.time())}_{int(time.perf_counter()*1000)}@example.com"
        response = requests.post(f"{BASE_URL}/api/users", json={"email": new_email, "password": "password"})
        self.log_response(response)
        self.assertEqual(response.status_code, 201)

    def test_users_register_409(self):
        print("\nTesting Register User (Conflict) - Expecting 409")
        # Try to register existing user
        response = requests.post(f"{BASE_URL}/api/users", json={"email": TEST_USER_EMAIL, "password": "password"})
        self.log_response(response)
        self.assertEqual(response.status_code, 409)

    def test_users_delete_204(self):
        print("\nTesting Delete User - Expecting 204")
        # Create a user to delete
        del_email = f"del_user_{int(time.time())}_{int(time.perf_counter()*1000)}@example.com"
        requests.post(f"{BASE_URL}/api/users", json={"email": del_email, "password": "password"})
        
        response = requests.delete(f"{BASE_URL}/api/users/{del_email}", headers=self.admin_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 204)

    def test_users_delete_401(self):
        print("\nTesting Delete User (Unauthorized) - Expecting 401")
        response = requests.delete(f"{BASE_URL}/api/users/{TEST_SELLER_EMAIL}")
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_users_delete_403(self):
        print("\nTesting Delete User (Forbidden) - Expecting 403")
        response = requests.delete(f"{BASE_URL}/api/users/{TEST_SELLER_EMAIL}", headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 403)

if __name__ == "__main__":
    import unittest
    unittest.main()
