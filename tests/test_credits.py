import requests
try:
    from .utils import BaseTestCase, BASE_URL
except ImportError:
    from utils import BaseTestCase, BASE_URL

class TestCredits(BaseTestCase):

    def test_credits_topup_201(self):
        print("\nTesting Topup Credits - Expecting 201")
        data = {"amount_cents": 5000}
        response = requests.post(f"{BASE_URL}/api/credits/topup", json=data, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 201)

    def test_credits_topup_401(self):
        print("\nTesting Topup Credits (Unauthorized) - Expecting 401")
        data = {"amount_cents": 5000}
        response = requests.post(f"{BASE_URL}/api/credits/topup", json=data)
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_credits_ledger_200(self):
        print("\nTesting Get Credits Ledger - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/credits/ledger", headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 200)

    def test_credits_ledger_401(self):
        print("\nTesting Get Credits Ledger (Unauthorized) - Expecting 401")
        response = requests.get(f"{BASE_URL}/api/credits/ledger")
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

if __name__ == "__main__":
    import unittest
    unittest.main()
