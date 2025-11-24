import requests
try:
    from .utils import BaseTestCase, BASE_URL
except ImportError:
    from utils import BaseTestCase, BASE_URL

class TestConfig(BaseTestCase):

    def test_config_put_200(self):
        print("\nTesting Update Config - Expecting 200")
        data = {"ratio_percent": 5.5, "bias_cents": 200}
        response = requests.put(f"{BASE_URL}/api/config/buyer-protection", json=data, headers=self.admin_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        
    def test_config_get_200(self):
        print("\nTesting Get Config - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/config/buyer-protection")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)


    def test_config_put_401(self):
        print("\nTesting Update Config (Unauthorized) - Expecting 401")
        data = {"ratio_percent": 5.5, "bias_cents": 200}
        response = requests.put(f"{BASE_URL}/api/config/buyer-protection", json=data)
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_config_put_403(self):
        print("\nTesting Update Config (Forbidden) - Expecting 403")
        data = {"ratio_percent": 5.5, "bias_cents": 200}
        response = requests.put(f"{BASE_URL}/api/config/buyer-protection", json=data, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 403)

if __name__ == "__main__":
    import unittest
    unittest.main()
