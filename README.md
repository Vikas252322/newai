# LuminaAI — AI Chat Assistant Web App

A production-ready Flask web application integrating Google's Gemini API to deliver a Claude-style chat experience.

## Project Structure

```
ai_chat_app/
├── app.py                  # App factory + entry point
├── config.py               # Configuration (env vars)
├── extensions.py           # db, login_manager, csrf
├── requirements.txt
├── .env.example
│
├── models/
│   ├── user_model.py       # User (auth + roles)
│   └── chat_model.py       # Chat sessions + messages
│
├── routes/
│   ├── auth_routes.py      # /login, /register, /logout
│   ├── main_routes.py      # /, /about, /features, /contact
│   └── chat_routes.py      # /dashboard, /chat, /api/chat, /admin-panel
│
├── templates/              # Jinja2 HTML templates
└── static/
    ├── css/style.css
    └── js/script.js + dashboard.js
```

## Public Pages
| URL | Page |
|-----|------|
| `/` | Homepage (hero + features preview) |
| `/about` | Project + tech stack info |
| `/features` | Detailed feature breakdown |
| `/contact` | Contact form |
| `/login` | User login |
| `/register` | Account creation |
| `/dashboard` | Chat interface (protected) |
| `/chat/<id>` | Specific chat session (protected) |
| `/admin-panel` | Admin panel — **hidden from UI** |

## Local Setup

```bash
# 1. Clone repo
git clone <your-repo-url>
cd ai_chat_app

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set environment variables
cp .env.example .env
# Edit .env with your Gemini API key + secret key

# 5. Run
python app.py
# Visit http://localhost:5000
```

## Deployment on Render

1. Push project to GitHub (no `.env` file)
2. Go to [render.com](https://render.com) → **New → Web Service**
3. Connect your GitHub repo
4. Configure:
   - **Environment:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
5. Add Environment Variables:
   - `SECRET_KEY` → random string (e.g. output of `python -c "import secrets; print(secrets.token_hex(32))"`)
   - `GEMINI_API_KEY` → your key from [Google AI Studio](https://aistudio.google.com/)
   - `ADMIN_EMAIL` → admin login email
   - `ADMIN_PASSWORD` → admin login password
6. Click **Deploy**

## Getting a Gemini API Key

1. Visit [aistudio.google.com](https://aistudio.google.com/)
2. Sign in with a Google account
3. Click **Get API Key** → **Create API key**
4. Copy the key → set as `GEMINI_API_KEY` on Render

## Admin Panel Access

The admin panel is **not linked anywhere in the public UI**.

To access it:
1. Log in with the admin account (credentials set via env vars)
2. Navigate to: `yourdomain.com/admin-panel`

## Security Features

- Passwords hashed with Werkzeug (pbkdf2:sha256)
- CSRF protection via Flask-WTF on all forms
- Session-based auth via Flask-Login
- API key stored in environment variables only
- Role-based access control (admin vs user)

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Flask (Python) |
| Database | SQLite + SQLAlchemy ORM |
| Auth | Flask-Login + Werkzeug |
| CSRF | Flask-WTF |
| AI API | Google Gemini 2.0 Flash |
| Frontend | HTML5 + CSS3 + Vanilla JS |
| Fonts | Syne + DM Sans (Google Fonts) |
| Deployment | Render (gunicorn) |
