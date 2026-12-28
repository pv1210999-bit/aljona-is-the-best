# Articles API

A small REST API for managing articles, built with Django and Django REST Framework (DRF). You can create, read, update and delete articles (CRUD), and they are stored in a SQLite database.

## How to run the project

You need Python 3.12 or newer. Run these commands in PowerShell from the project folder:

```powershell
# 1. Create a virtual environment (skip if .venv already exists)
python -m venv .venv

# 2. Install the dependencies
.venv\Scripts\python.exe -m pip install -r requirements.txt

# 3. Create the database tables
.venv\Scripts\python.exe manage.py migrate

# 4. Start the server
.venv\Scripts\python.exe manage.py runserver
```

Then open http://127.0.0.1:8000/api/articles/. Press `Ctrl+C` in the terminal to stop the server.

To run the automated tests:

```powershell
.venv\Scripts\python.exe manage.py test
```

To use the admin site at http://127.0.0.1:8000/admin/, first create a user with `.venv\Scripts\python.exe manage.py createsuperuser`.

## Endpoints

| Method | URL | What it does | Success | Errors |
|---|---|---|---|---|
| GET | `/api/articles/` | List all articles, newest first | 200 | – |
| GET | `/api/articles/{id}/` | Get one article | 200 | 404 |
| POST | `/api/articles/` | Create an article | 201 | 400 |
| PATCH | `/api/articles/{id}/` | Change some fields of an article | 200 | 400, 404 |
| DELETE | `/api/articles/{id}/` | Delete an article | 204 | 404 |

400 means the data was invalid, and 404 means there is no article with that id.

Example body for POST:

```json
{
    "title": "My first article",
    "content": "Hello!"
}
```

There is no authentication yet, so anyone who can reach the API can change the data. Keep it to local development for now.

## Screenshots

**Create an article (201)**

![Creating an article](docs/screenshots/1-create.png)

**List all articles (200)**

![List of articles](docs/screenshots/2-list.png)

**Update the title of article 2 (200).** `content` stays the same and `updated_at` changes.

![Updating an article](docs/screenshots/3-update.png)

**Delete article 4 (204)**

![Deleting an article](docs/screenshots/4-delete.png)

**Ask for article 4 after deleting it (404)**

![Deleted article is not found](docs/screenshots/5-deleted-404.png)

## How it works

A request passes through these parts:

```text
request → urls.py → views.py → serializers.py → models.py → database
```

The response travels back the other way, as JSON.

| File | Its job |
|---|---|
| `config/settings.py` | Project settings, including the list of installed apps |
| `config/urls.py` | Main list of URLs; sends `/api/` to the `articles` app |
| `articles/urls.py` | Connects `/api/articles/` to the view |
| `articles/views.py` | Handles the list, get, create, update and delete operations |
| `articles/serializers.py` | Checks incoming data and converts articles to and from JSON |
| `articles/models.py` | Describes the `Article` table |
| `articles/migrations/` | Instructions for creating the table in the database |
| `articles/admin.py` | Shows articles in the Django admin site |
| `articles/tests.py` | Automated tests |

## What we built, step by step

### Step 1: The Article model

- **What:** the `Article` model, with `id`, `title`, `content`, `created_at` and `updated_at`.
- **Learn:** a model is a Python class that describes one database table. Each attribute is a column, and each object is a row.
- **Learn:** a migration turns the model into a real table. `makemigrations` writes the instructions, and `migrate` runs them.

### Step 2: The API endpoints

- **What:** five endpoints for working with articles over HTTP.
- **Learn:** the HTTP method says what to do (`GET` reads, `POST` creates, `PATCH` updates, `DELETE` deletes), and the URL says which article to do it to.
- **Learn:** DRF's `ModelViewSet` already contains the code for these operations, so `views.py` stays short.

### Step 3: Testing

- **What:** 14 automated tests, plus a check of the running server with real requests.
- **Learn:** automated tests use a separate temporary database, so they never touch your own articles.
- **Learn:** it's worth testing failures too, such as an empty title (400) or a deleted article (404).

### Step 4: This README

- **What:** a project description, instructions for running it, and screenshots.
- **Learn:** `README.md` is the first file people open. It's written in Markdown, which sites such as GitHub display as a formatted page.

### Step 5: Saving the work in Git

- **What:** a `.gitignore` file, and a commit with everything above.
- **Learn:** a commit is a saved snapshot of the project that you can return to later.
- **Learn:** `.gitignore` lists files Git should skip, such as your local database (`db.sqlite3`) and Python's cache files.
