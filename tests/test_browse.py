import requests
try:
    from .utils import BaseTestCase, BASE_URL
except ImportError:
    from utils import BaseTestCase, BASE_URL

class TestBrowse(BaseTestCase):

    def test_browse_get_200(self):
        print("\nTesting Browse Listings - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)

if __name__ == "__main__":
    import unittest
    unittest.main()
