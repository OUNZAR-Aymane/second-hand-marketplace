import requests
import time
try:
    from .utils import BaseTestCase, BASE_URL
except ImportError:
    from utils import BaseTestCase, BASE_URL

class TestBrowse(BaseTestCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Create categories
        cls.category_electronics = cls._create_test_category("Electronics")
        cls.category_books = cls._create_test_category("Books")
        cls.category_clothing = cls._create_test_category("Clothing")
        
        # Create varied listings for testing filters
        cls.listings = []
        
        # Electronics listings
        cls.listings.append(cls._create_test_listing(
            "Laptop Dell XPS", "High-performance laptop", 
            150000, 2000, cls.category_electronics
        ))
        cls.listings.append(cls._create_test_listing(
            "iPhone 12", "Smartphone in good condition",
            50000, 1000, cls.category_electronics
        ))
        cls.listings.append(cls._create_test_listing(
            "Wireless Headphones", "Noise-canceling headphones",
            8000, 500, cls.category_electronics
        ))
        
        # Books listings
        cls.listings.append(cls._create_test_listing(
            "Python Programming Book", "Learn Python from scratch",
            2000, 300, cls.category_books
        ))
        cls.listings.append(cls._create_test_listing(
            "Harry Potter Collection", "Complete series in good condition",
            5000, 800, cls.category_books
        ))
        
        # Clothing listings
        cls.listings.append(cls._create_test_listing(
            "Winter Jacket", "Warm winter jacket, size M",
            3500, 600, cls.category_clothing
        ))
        cls.listings.append(cls._create_test_listing(
            "Running Shoes Nike", "Size 42, barely used",
            6000, 700, cls.category_clothing
        ))
        cls.listings.append(cls._create_test_listing(
            "Vintage Leather Jacket", "Classic style leather jacket",
            12000, 900, cls.category_clothing
        ))
        
        # Mixed price ranges
        cls.listings.append(cls._create_test_listing(
            "Budget Phone", "Entry-level smartphone",
            10000, 500, cls.category_electronics
        ))
        cls.listings.append(cls._create_test_listing(
            "Designer Dress", "Elegant evening dress",
            25000, 1500, cls.category_clothing
        ))
        
        time.sleep(0.5)  # Give server time to process
    
    @classmethod
    def _create_test_category(cls, name):
        data = {"name": f"{name}_{int(time.time())}_{int(time.perf_counter()*1000)}", "parent_id": None}
        response = requests.post(f"{BASE_URL}/api/categories", json=data, headers=cls.admin_headers)
        return response.json()['id']
    
    @classmethod
    def _create_test_listing(cls, title, description, price_cents, shipping_cents, category_id):
        data = {
            "title": title,
            "description": description,
            "price_cents": price_cents,
            "shipping_cents": shipping_cents,
            "category_id": category_id,
            "photos": [{"url": f"http://example.com/photo_{int(time.time())}_{int(time.perf_counter()*1000)}.jpg", "is_thumbnail": True}]
        }
        response = requests.post(f"{BASE_URL}/api/listings", json=data, headers=cls.seller_headers)
        return response.json()['id']

    def test_browse_get_200(self):
        print("\nTesting Browse Listings (No Filters) - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn('items', data)
        self.assertIn('total_items', data)
        self.assertGreaterEqual(len(data['items']), 10)  # We created 10 listings

    def test_browse_filter_by_search_query(self):
        print("\nTesting Browse with Search Query (q=laptop) - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?q=laptop")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # Should find "Laptop Dell XPS"
        self.assertGreater(len(data['items']), 0)
        # Verify search results contain the query term
        found_laptop = any('laptop' in item['title'].lower() or 'laptop' in item['description'].lower() 
                          for item in data['items'])
        self.assertTrue(found_laptop)

    def test_browse_filter_by_search_query_description(self):
        print("\nTesting Browse with Search Query in Description (q=python) - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?q=python")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertGreater(len(data['items']), 0)
        found_python = any('python' in item['title'].lower() or 'python' in item['description'].lower() 
                          for item in data['items'])
        self.assertTrue(found_python)

    def test_browse_filter_by_category(self):
        print(f"\nTesting Browse with Category Filter (category_id={self.category_electronics}) - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?category_id={self.category_electronics}")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # Should find 4 electronics listings
        self.assertGreaterEqual(len(data['items']), 4)
        # All items should be in electronics category
        for item in data['items']:
            if item['id'] in self.listings:
                self.assertEqual(item['category_id'], self.category_electronics)

    def test_browse_filter_by_min_price(self):
        print("\nTesting Browse with Min Price Filter (min_price_cents=10000) - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?min_price_cents=10000")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # All results should have price >= 10000
        for item in data['items']:
            self.assertGreaterEqual(item['price_cents'], 10000)

    def test_browse_filter_by_max_price(self):
        print("\nTesting Browse with Max Price Filter (max_price_cents=5000) - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?max_price_cents=5000")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # All results should have price <= 5000
        for item in data['items']:
            self.assertLessEqual(item['price_cents'], 5000)

    def test_browse_filter_by_price_range(self):
        print("\nTesting Browse with Price Range (min=5000, max=15000) - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?min_price_cents=5000&max_price_cents=15000")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # All results should be in range
        for item in data['items']:
            self.assertGreaterEqual(item['price_cents'], 5000)
            self.assertLessEqual(item['price_cents'], 15000)

    def test_browse_filter_by_min_total(self):
        print("\nTesting Browse with Min Total Filter (min_total_cents=20000) - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?min_total_cents=20000")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # All results should have (price + shipping) >= 20000
        for item in data['items']:
            total = item['price_cents'] + item['shipping_cents']
            self.assertGreaterEqual(total, 20000)

    def test_browse_filter_by_max_total(self):
        print("\nTesting Browse with Max Total Filter (max_total_cents=10000) - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?max_total_cents=10000")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # All results should have (price + shipping) <= 10000
        for item in data['items']:
            total = item['price_cents'] + item['shipping_cents']
            self.assertLessEqual(total, 10000)

    def test_browse_sort_by_price_asc(self):
        print("\nTesting Browse Sort by Price Ascending - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?sort=price&order=asc")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # Verify ascending order
        prices = [item['price_cents'] for item in data['items']]
        self.assertEqual(prices, sorted(prices))

    def test_browse_sort_by_price_desc(self):
        print("\nTesting Browse Sort by Price Descending - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?sort=price&order=desc")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # Verify descending order
        prices = [item['price_cents'] for item in data['items']]
        self.assertEqual(prices, sorted(prices, reverse=True))

    def test_browse_sort_by_total_asc(self):
        print("\nTesting Browse Sort by Total Ascending - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?sort=total&order=asc")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # Verify ascending order by total
        totals = [item['price_cents'] + item['shipping_cents'] for item in data['items']]
        self.assertEqual(totals, sorted(totals))

    def test_browse_sort_by_total_desc(self):
        print("\nTesting Browse Sort by Total Descending - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?sort=total&order=desc")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # Verify descending order by total
        totals = [item['price_cents'] + item['shipping_cents'] for item in data['items']]
        self.assertEqual(totals, sorted(totals, reverse=True))

    def test_browse_pagination(self):
        print("\nTesting Browse with Pagination (page=1, page_size=3) - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?page=1&page_size=3")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['page'], 1)
        self.assertEqual(data['page_size'], 3)
        self.assertLessEqual(len(data['items']), 3)

    def test_browse_pagination_page_2(self):
        print("\nTesting Browse with Pagination Page 2 (page=2, page_size=3) - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?page=2&page_size=3")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['page'], 2)
        self.assertEqual(data['page_size'], 3)

    def test_browse_combined_filters(self):
        print("\nTesting Browse with Combined Filters - Expecting 200")
        # Search for electronics with price between 5000 and 60000, sorted by price
        response = requests.get(
            f"{BASE_URL}/api/browse/listings?"
            f"category_id={self.category_electronics}&"
            f"min_price_cents=5000&max_price_cents=60000&"
            f"sort=price&order=asc"
        )
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # Verify all filters applied
        for item in data['items']:
            if item['id'] in self.listings:
                self.assertEqual(item['category_id'], self.category_electronics)
                self.assertGreaterEqual(item['price_cents'], 5000)
                self.assertLessEqual(item['price_cents'], 60000)
        # Verify sorting
        prices = [item['price_cents'] for item in data['items']]
        self.assertEqual(prices, sorted(prices))

    def test_browse_search_with_sorting(self):
        print("\nTesting Browse with Search and Sorting - Expecting 200")
        response = requests.get(f"{BASE_URL}/api/browse/listings?q=jacket&sort=price&order=desc")
        self.log_response(response)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        # Should find jacket listings sorted by price descending
        if len(data['items']) > 1:
            prices = [item['price_cents'] for item in data['items']]
            self.assertEqual(prices, sorted(prices, reverse=True))

if __name__ == "__main__":
    import unittest
    unittest.main()
