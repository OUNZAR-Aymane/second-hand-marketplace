📘 IMT Second-Hand Marketplace

This is a platform dedicated to selling and buying second-hand clothes and accessories.

📦 Installation

Clone this project from GitLab ussing this link https://gitlab-df.imt-atlantique.fr/web-app-2025-2026/group-12/second-hand-marketplace.git

▶️ Running the Application

Use a virtual environment to lunch the app, install the required dependencies listed in requirements.txt in the virtual environment.
Then run in the app directory: python -m app.app

🧪 Running Tier A API Tests

Run the unit tests in the /app/tests folder.

👤 Test Accounts

The database has also already been popolated in the /app/database/database.py file with a User (admin) and some of it listings to test the frontend.

Role	Email	         Password
Admin	admin@test.test adminpass

You can add new users (buyers and sellers) by signing up and logging in.
However you have to enter an adress to purchase (as specified in the Tier A).

🏗️ Technical Choices

Backend:
  - Mainly written in python and using flask.
  - We implemented the models as classes.
  - Added the API routes given in Tier A.
  - We initialize the database.
  - Populating database with admin in database initialisation

Frontend:
  - Using HTML, CSS, JS, and Jinja2 (static and templates folders)
  - Added the web routes to travel the web pages.

🗄️  Project structure 
├── app
│   ├── __init__.py
│   ├── api // the api Tier A routes
│   │   ├── __init__.py
│   │   ├── __pycache__
│   │   ├── addresses_routes.py
│   │   ├── browse_routes.py
│   │   ├── categories_routes.py
│   │   ├── config_routes.py
│   │   ├── config.py
│   │   ├── credits_routes.py
│   │   ├── listings_routes.py
│   │   ├── photos_routes.py
│   │   ├── purchases_routes.py
│   │   └── users_routes.py
│   ├── app.py 
│   ├── database
│   │   ├── __init__.py
│   │   ├── database.db
│   │   ├── database.py //initialize database
│   │   ├── models.py 
│   │   └── populate_database
│   │       ├── __init__.py
│   │       ├── __pycache__
│   │       ├── photos
│   │       │   ├── boot.png
│   │       │   ├── sneaker.jpeg
│   │       │   └── t-shirt.jpg
│   │       └── populate_database.py
│   ├── static
│   │   ├── css
│   │   │   ├── base.css
│   │   │   ├── create_listing.css
│   │   │   ├── index.css
│   │   │   ├── listing_page.css
│   │   │   └── profile.css
│   │   ├── img
│   │   │   ├── home_image.jpg
│   │   │   └── sample.jpg
│   │   └── js
│   │       ├── browse_results.js
│   │       ├── create_listing.js
│   │       ├── index.js
│   │       ├── listing_page.js
│   │       └── profile.js
│   ├── templates
│   │   ├── base.html
│   │   ├── browse_results.html
│   │   ├── browse.html
│   │   ├── create_listing.html
│   │   ├── index.html
│   │   ├── listing_page.html
│   │   ├── login.html
│   │   ├── profile.html
│   │   ├── purchase.html
│   │   └── signup.html
│   ├── uploads
│   └── web // web routes
│       ├── __init__.py
│       ├── __pycache__
│       ├── browse_routes.py
│       ├── config.py
│       ├── index_routes.py
│       ├── listing_routes.py
│       ├── login_routes.py
│       ├── logout_routes.py
│       ├── profile_routes.py
│       ├── purchase_routes.py
│       └── signup_routes.py
├── env
│   ├── bin
│   ├── include
│   ├── lib
│   └── pyvenv.cfg
├── full_openapi.yaml
├── README.md
├── requirements.txt
├── tests
│   ├── __init__.py
│   ├── __pycache__
│   ├── photo_samples
│   │   ├── sample.heic
│   │   ├── sample.png
│   │   └── sample.webp
│   ├── test_addresses.py
│   ├── test_browse.py
│   ├── test_categories.py
│   ├── test_config.py
│   ├── test_credits.py
│   ├── test_listings.py
│   ├── test_photos.py
│   ├── test_purchases.py
│   ├── test_users.py
│   └── utils.py
└── web
    └── __pycache__
        └── routes.cpython-312.pyc
