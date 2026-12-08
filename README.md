# Curiosity Tracker v0.1

Curiosity Tracker is a Chrome extension and FastAPI service for saving web pages, classifying them with Laya AI, and viewing topic summaries and insights.

## Features

- Save the active browser tab as a user's saved item.
- Classify saved items by topic, subtopic, and difficulty.
- Retrieve saved items and their classifications.
- Summarize a user's topics and identify their most frequent topics and subtopics.
- Store users, saved items, and classifications in PostgreSQL.

## Technology

- Python, FastAPI, Pydantic, and SQLAlchemy
- PostgreSQL with `psycopg2`
- Laya AI for classification
- Chrome Manifest V3 extension

## Requirements

- Python 3.15.x for the documented Windows setup
- PostgreSQL
- Google Chrome

The project pins SQLAlchemy to 1.4.54. Install packages with `pip` as shown below.

## Setup and Run

From the project root in PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

Create a root `.env` file and set the connection string for your PostgreSQL database:

```env
DATABASE_URL=postgresql+psycopg2://<username>:<password>@localhost:5432/<database>
```

Start PostgreSQL, then run the backend from the project root:

```powershell
python -m uvicorn backend.main:app --reload
```

The API is served at `http://127.0.0.1:8000`.

Interactive API reference:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

The backend creates missing SQLAlchemy tables at startup. It does not migrate existing tables. Keep `.env` local; it contains database credentials.

## API Endpoints

Base URL: `http://127.0.0.1:8000`

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `GET` | `/` | Health check |
| `POST` | `/api/users` | Create a user |
| `GET` | `/api/users/{user_id}` | Get a user |
| `POST` | `/api/saved_items` | Save an item and classify it |
| `GET` | `/api/users/{user_id}/saved_items` | List a user's saved items |
| `GET` | `/api/saved_items/{item_id}` | Get a saved item |
| `GET` | `/api/saved_items/{item_id}/classification` | Get an item's classification |
| `GET` | `/api/users/{user_id}/topic_summary` | Count classifications by topic |
| `GET` | `/api/users/{user_id}/insights` | Return the most frequent topics and subtopics |

### Example requests

Create a user:

```json
{
  "email": "user@example.com",
  "password": "at-least-8-characters"
}
```

Save an item:

```json
{
  "title": "An interesting article",
  "description": "A short summary or description of the page.",
  "url": "https://example.com/article",
  "user_id": 1
}
```

User passwords are hashed with bcrypt. Passwords must be at least 8 characters and no more than 72 UTF-8 bytes. User creation returns `201`; a duplicate email returns `400`. Missing resources return `404`. Invalid request data returns `422`.

Classifications include a topic (`AI`, `Programming`, `Psychology`, `Neuroscience`, `Business`, `Economics`, `Design`, or `Science`), a subtopic (`Habits`, `Motivation`, `Decision Making`, `Learning`, `Attention`, or `Memory`), and a depth (`Beginner`, `Intermediate`, or `Advanced`).

## Chrome Extension

Load the unpacked extension:

1. Start the backend and create a user. The extension currently submits `user_id: 1`.
2. Visit `chrome://extensions` and enable **Developer mode**.
3. Select **Load unpacked** and choose the `extension` directory.
4. Open a web page, open the Curiosity Tracker popup, and click **Interesting**.

The popup sends the active tab's title and URL to `http://127.0.0.1:8000/api/saved_items`; it uses the title as the description. The popup currently has no `status` element, although its JavaScript attempts to display status messages.

## Current Limitations

- There is no login, session, or authorization flow. API operations use numeric user IDs; the extension is hard-coded to user ID `1`.
- The saved-item request schema allows `description` to be omitted, but Laya classification requires a string description. Provide one to avoid a server error.
- Saving a record commits it before classification runs. If classification fails, the saved item may exist without a classification.
- `supabase/schema.sql` and the Supabase package are not used by the application. The SQLAlchemy models in `backend/db_models.py` define the active schema.
- The extension manifest declares `activeTab` and `storage`; the popup does not currently use the storage API.

## Project Layout

```text
backend/      FastAPI app, database setup, models, schemas, and Laya service
extension/    Chrome extension manifest and popup
supabase/     Unused Supabase schema file
README.md     Project documentation
```
