import requests
import os
try:
    from .utils import BaseTestCase, BASE_URL
except ImportError:
    from utils import BaseTestCase, BASE_URL

class TestPhotos(BaseTestCase):

    def _upload_photo(self, filename='sample.jpg'):
        # Use actual image file from photo_samples folder
        photo_path = os.path.join(os.path.dirname(__file__), 'photo_samples', filename)
        with open(photo_path, 'rb') as f:
            files = {'file': (filename, f, self._get_mime_type(filename))}
            response = requests.post(f"{BASE_URL}/api/photos", files=files, headers=self.user_headers)
        return response
    
    def _get_mime_type(self, filename):
        ext = filename.split('.')[-1].lower()
        mime_types = {
            'jpg': 'image/jpeg',
            'jpeg': 'image/jpeg',
            'png': 'image/png',
            'webp': 'image/webp',
            'heic': 'image/heic'
        }
        return mime_types.get(ext, 'application/octet-stream')

    def test_photos_upload_jpg_201(self):
        print("\nTesting Upload Photo (JPG) - Expecting 201")
        response = self._upload_photo()
        self.log_response(response)
        self.assertEqual(response.status_code, 201)
    
    def test_photos_upload_png_201(self):
        print("\nTesting Upload Photo (PNG) - Expecting 201")
        response = self._upload_photo('sample.png')
        self.log_response(response)
        self.assertEqual(response.status_code, 201)

    def test_photos_upload_webp_201(self):
        print("\nTesting Upload Photo (WEBP) - Expecting 201")
        response = self._upload_photo('sample.webp')
        self.log_response(response)
        self.assertEqual(response.status_code, 201)

    def test_photos_upload_400(self):
        print("\nTesting Upload Photo (Bad Request) - Expecting 400")
        response = requests.post(f"{BASE_URL}/api/photos", headers=self.user_headers)
        self.log_response(response)
        self.assertEqual(response.status_code, 400)

    def test_photos_upload_401(self):
        print("\nTesting Upload Photo (Unauthorized) - Expecting 401")
        photo_path = os.path.join(os.path.dirname(__file__), 'photo_samples', 'sample.jpg')
        with open(photo_path, 'rb') as f:
            files = {'file': ('sample.jpg', f, 'image/jpeg')}
            response = requests.post(f"{BASE_URL}/api/photos", files=files)
        self.log_response(response)
        self.assertEqual(response.status_code, 401)

    def test_photos_upload_415(self):
        print("\nTesting Upload Photo (Unsupported Media Type) - Expecting 415")
        # Use HEIC file as an example of unsupported file type
        photo_path = os.path.join(os.path.dirname(__file__), 'photo_samples', 'sample.heic')
        with open(photo_path, 'rb') as f:
            files = {'file': ('sample.heic', f, 'image/heic')}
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
