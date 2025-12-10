# 📘 IMT Second-Hand Marketplace

A web platform for buying and selling second-hand clothes and accessories.

---

## 📋 Table of Contents

- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
  - [Option 1: Using Python Virtual Environment (venv)](#option-1-using-python-virtual-environment-venv)
  - [Option 2: Using Docker](#option-2-using-docker)
- [Running the Application](#-running-the-application)
- [Running Tests](#-running-tests)
- [Test Accounts](#-test-accounts)
- [Project Structure](#-project-structure)

---

## 🔧 Prerequisites

Before you begin, make sure you have the following installed on your computer:

### For Option 1 (Virtual Environment):
- **Python 3.11 or higher** - [Download Python](https://www.python.org/downloads/)
- **Git** - [Download Git](https://git-scm.com/downloads)

### For Option 2 (Docker):
- **Docker Desktop** - [Download Docker Desktop](https://www.docker.com/products/docker-desktop/)
- **Git** - [Download Git](https://git-scm.com/downloads)

> 💡 **Tip for beginners**: If you're not sure which option to choose:
> - **Choose Virtual Environment** if you want to learn Python development and see how things work
> - **Choose Docker** if you want a quick setup without worrying about Python versions or dependencies

---

## 📦 Installation

### Step 1: Clone the Repository

First, open a terminal (Command Prompt on Windows, Terminal on Mac/Linux) and run:

```bash
git clone https://gitlab-df.imt-atlantique.fr/web-app-2025-2026/group-12/second-hand-marketplace.git
```

Then navigate into the project folder:

```bash
cd second-hand-marketplace
```

---

### Option 1: Using Python Virtual Environment (venv)

A virtual environment is an isolated Python environment that keeps this project's dependencies separate from other projects on your computer.

#### Step 1: Create a Virtual Environment

**On Windows (Command Prompt):**
```cmd
python -m venv env
```

**On Windows (PowerShell):**
```powershell
python -m venv env
```

**On macOS/Linux:**
```bash
python3 -m venv env
```

> 📁 This creates a folder called `env` in your project directory.

#### Step 2: Activate the Virtual Environment

**On Windows (Command Prompt):**
```cmd
env\Scripts\activate.bat
```

**On Windows (PowerShell):**
```powershell
env\Scripts\Activate.ps1
```

**On macOS/Linux:**
```bash
source env/bin/activate
```

> ✅ You'll know it's activated when you see `(env)` at the beginning of your terminal prompt.

#### Step 3: Install Dependencies

With the virtual environment activated, install the required packages:

```bash
pip install -r requirements.txt
```

> 📦 This installs Flask and other libraries needed for the application.

#### Step 4: Run the Application

```bash
python -m app.app
```

> 🌐 The application will start and be available at: **http://localhost:5000**

#### Deactivating the Virtual Environment

When you're done working, you can deactivate the virtual environment:

```bash
deactivate
```

---

### Option 2: Using Docker

Docker runs the application in a container, which is like a lightweight virtual machine. This ensures the app runs the same way on any computer.

#### Step 1: Make Sure Docker is Running

- Open Docker Desktop
- Wait until it shows "Docker is running" (you'll see a green indicator)

#### Step 2: Build and Run with Docker Compose

**To run the application:**

```bash
docker-compose up app
```

> 🌐 The application will start and be available at: **http://localhost:5000**

**To run in the background (detached mode):**

```bash
docker-compose up -d app
```

**To stop the application:**

```bash
docker-compose down
```

#### Alternative: Development Container

If you want to work inside the container (for development):

```bash
docker-compose run dev
```

This gives you a bash shell inside the container where you can run commands manually.

---

## ▶️ Running the Application

### Using Virtual Environment:
```bash
# Make sure venv is activated first!
python -m app.app
```

### Using Docker:
```bash
docker-compose up app
```

Once running, open your web browser and go to: **http://localhost:5000**

---

## 🧪 Running Tests

### Using Virtual Environment:
Lunch the virtual Environment, then run test files.

### Using Docker:
Attach VS Code to a container and run test files.

---

## 👤 Test Accounts

The database comes pre-populated with a test user:

| Field    | Value              |
|----------|-------------------|
| Email    | `admin@imt.test`  |
| Password | `adminpass`       |

This account already has some listings to help you test the frontend.

### Creating New Accounts

You can create new accounts by:
1. Going to the signup page
2. Filling in your details
3. Logging in

> ⚠️ **Note**: To make a purchase, you must first add a shipping address in your profile.

---

## 🏗️ Technical Choices

### Backend:
- **Python** with **Flask** framework
- **SQLAlchemy** for database management
- **Flask-Login** for user authentication
- Models implemented as Python classes
- RESTful API following Tier A specifications

### Frontend:
- **HTML5** for structure
- **CSS3** for styling
- **JavaScript** for interactivity
- **Jinja2** templating engine (integrated with Flask)
- **Bootstrap** for responsive design

### Database:
- **SQLite** (file-based, no separate server needed)
- Pre-populated with sample data on first run

---

## 🗄️ Project Structure

```
second-hand-marketplace/
├── app/                          # Main application folder
│   ├── __init__.py
│   ├── app.py                    # Application entry point
│   ├── api/                      # REST API routes (Tier A)
│   │   ├── addresses_routes.py
│   │   ├── browse_routes.py
│   │   ├── categories_routes.py
│   │   ├── config_routes.py
│   │   ├── credits_routes.py
│   │   ├── listings_routes.py
│   │   ├── photos_routes.py
│   │   ├── purchases_routes.py
│   │   └── users_routes.py
│   ├── database/                 # Database models and initialization
│   │   ├── database.py           # Database setup
│   │   ├── models.py             # Data models (User, Listing, etc.)
│   │   └── populate_database/    # Sample data for testing
│   ├── static/                   # Static files
│   │   ├── css/                  # Stylesheets
│   │   ├── images/               # Image assets
│   │   └── js/                   # JavaScript files
│   ├── templates/                # HTML templates (Jinja2)
│   ├── uploads/                  # User-uploaded images
│   └── web/                      # Web page routes
├── tests/                        # Unit tests
│   ├── test_addresses.py
│   ├── test_browse.py
│   ├── test_categories.py
│   ├── test_credits.py
│   ├── test_listings.py
│   ├── test_photos.py
│   ├── test_purchases.py
│   └── test_users.py
├── docker-compose.yml            # Docker Compose configuration
├── Dockerfile                    # Docker image definition
├── requirements.txt              # Python dependencies
├── full_openapi.yaml             # API specification
└── README.md                     # This file
```

---

## 👥 Contributors

Group 12 - IMT Atlantique Web Application Project 2025-2026
OUNZAR Aymane et YAOU Reda

---

## 📄 License

This project is for educational purposes as part of the IMT Atlantique curriculum.

