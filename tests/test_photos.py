import requests
try:
    from .utils import BaseTestCase, BASE_URL
except ImportError:
    from utils import BaseTestCase, BASE_URL

class TestPhotos(BaseTestCase):

    def _upload_photo(self):
        # Create a dummy image file
        files = {'file': ('test.jpg', b'fakeimagecontent', 'image/jpeg')}
        response = requests.post(f"{BASE_URL}/api/photos", files=files, headers=self.user_headers)
        return response

    def test_photos_upload_201(self):
        print("\nTesting Upload Photo - Expecting 201")
        response = self._upload_photo()
        self.log_response(response)
        self.assertEqual(response.status_code, 201)

    def test_photos_upload_400(self):
        print("\nTesting Upload Photo (Bad Request) - Expecting 400")
        response = requests.post(f"{BASE_URL}/api/photos", headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 400)

    def test_photos_upload_401(self):
        print("\nTesting Upload Photo (Unauthorized) - Expecting 401")
        files = {'file': ('test.jpg', b'fakeimagecontent', 'image/jpeg')}
        response = requests.post(f"{BASE_URL}/api/photos", files=files)
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_photos_upload_415(self):
        print("\nTesting Upload Photo (Unsupported Media Type) - Expecting 415")
        files = {'file': ('test.txt', b'textcontent', 'text/plain')}
        response = requests.post(f"{BASE_URL}/api/photos", files=files, headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 415)

    def test_photos_get_200(self):
        print("\nTesting Get Photo - Expecting 200")
        upload_response = self._upload_photo()
        photo_url = upload_response.json()['url']
        # Extract photo_id from URL (assuming standard format)
        # URL: http://localhost:5000/api/photos/{photo_id}
        photo_id = photo_url.split('/')[-1]
        
        response = requests.get(f"{BASE_URL}/api/photos/{photo_id}")
        # Binary content, don't log full body
        print(f"\n[{response.request.method}] {response.url} - {response.status_code}")
        self.assertEqual(response.status_code, 200)

    def test_photos_get_404(self):
        print("\nTesting Get Photo (Not Found) - Expecting 404")
        response = requests.get(f"{BASE_URL}/api/photos/nonexistent_photo.jpg")
        self.log_response(response)
        self.assertEqual(response.status_code, 404)

if __name__ == "__main__":
    import unittest
    unittest.main()
