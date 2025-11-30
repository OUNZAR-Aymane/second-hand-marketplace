import os
import requests

BASE_URL = "http://localhost:5000"
EMAIL = "test_user@imt.test"
PASSWORD = "testpass"
HEADERS = {"X-User-Email": EMAIL}
ADMIN_HEADERS = {"X-User-Email": "admin@imt.test"}


def get_mime_type(filename):
    ext = filename.split('.')[-1].lower()
    mime_types = {
        'jpg': 'image/jpeg',
        'jpeg': 'image/jpeg',
        'png': 'image/png',
        'webp': 'image/webp',
        'heic': 'image/heic'
    }
    return mime_types.get(ext, 'application/octet-stream')

def upload_photo(filename, headers):
    # Use actual image file from photo_samples folder
    photo_path = os.path.join(os.path.dirname(__file__), 'photos', filename)
    if headers is None:
        headers = HEADERS
    with open(photo_path, 'rb') as f:
        files = {'file': (filename, f, get_mime_type(filename))}
        response = requests.post(f"{BASE_URL}/api/photos", files=files, headers=headers)
    return response



def populate_database():
    # ----------------------
    # USERS
    # ----------------------
    response = requests.post(f"{BASE_URL}/api/users", json={"email": EMAIL, "password": PASSWORD})
    print(f"Created user: {response.status_code}")

    # ----------------------
    # ADDRESSES
    # ----------------------
    addr1 = {
    "line1": "123 Main St",
    "line2": None,
    "city": "Paris",
    "postal_code": "75001"
    }
    response = requests.post(f"{BASE_URL}/api/addresses", json=addr1, headers=HEADERS)
    print(f"Created address: {response.status_code}")

    # ----------------------
    # CATEGORIES
    # ----------------------
    response = requests.post(f"{BASE_URL}/api/categories", json={"name": "shoes", "parent_id": None}, headers=ADMIN_HEADERS)
    cat_shoes_id = response.json()["id"]
    print(f"Created category shoes: {response.status_code}")
    response = requests.post(f"{BASE_URL}/api/categories", json={"name": "tops", "parent_id": None}, headers=ADMIN_HEADERS)
    cat_tops_id = response.json()["id"]
    print(f"Created category tops: {response.status_code}")
    # ----------------------
    # PHOTOS
    # ----------------------
    t_shirt_photo = upload_photo("t-shirt.jpg", HEADERS).json()['url']
    print(f"Uploaded photo t-shirt.jpg: {t_shirt_photo}")
    boot_photo = upload_photo("boot.png", HEADERS).json()['url']
    print(f"Uploaded photo boot.png: {boot_photo}")
    sneaker_photo = upload_photo("sneaker.jpeg", HEADERS).json()['url']
    print(f"Uploaded photo sneaker.jpeg: {sneaker_photo}")

    # ----------------------
    # LISTINGS
    # ----------------------
    listing1 = {
    "title": "Boot",
    "description": "A sturdy pair of boots.",
    "price_cents": 1500,
    "shipping_cents": 300,
    "category_id": cat_shoes_id,
    "status": "active",
    "photos": [{'url': boot_photo, 'is_thumbnail': True}]
    }

    listing2 = {
    "title": "sneaker",
    "description": "A sporty sneaker.",
    "price_cents": 2500,
    "shipping_cents": 400,
    "category_id": cat_shoes_id,
    "status": "active",
    "photos": [{'url': sneaker_photo, 'is_thumbnail': True}]
    }

    listing3 = {
    "title": "t-shirt",
    "description": "A comfortable cotton t-shirt.",
    "price_cents": 2500,
    "shipping_cents": 400,
    "category_id": cat_tops_id,
    "status": "active",
    "photos": [{'url': t_shirt_photo, 'is_thumbnail': True}]
    }

    response = requests.post(f"{BASE_URL}/api/listings", json=listing1, headers=HEADERS)
    print(f"Created listing boot: {response.status_code}")
    response = requests.post(f"{BASE_URL}/api/listings", json=listing2, headers=HEADERS)
    print(f"Created listing sneaker: {response.status_code}")
    response = requests.post(f"{BASE_URL}/api/listings", json=listing3, headers=HEADERS)
    print(f"Created listing t-shirt: {response.status_code}")

if __name__ == "__main__":
    populate_database()

