# Guestbook — a tiny end-to-end webapp

A learning project. Visitors type their name + a message, hit submit, and the
note appears on the page for everyone to see. Backend, frontend, database,
and public deployment — all the moving parts of a real webapp, kept small
enough to read in one sitting.

## How it works

```
┌─────────┐   GET /              ┌──────────────┐   SELECT * FROM messages   ┌──────────┐
│ Browser │ ───────────────────▶ │   FastAPI    │ ─────────────────────────▶ │  SQLite  │
│         │ ◀─── HTML page ───── │  (main.py)   │ ◀──────── rows ─────────── │ (.db file)│
│         │                      └──────────────┘                            └──────────┘
│         │   POST /messages           │
│         │ ───────────────────▶       │  INSERT INTO messages
│         │ ◀── 303 redirect to / ─────┘
└─────────┘
```

Three files do the real work:

| File | What it is |
| ---- | ---------- |
| [main.py](main.py) | The FastAPI app: routes, DB code, all of it (~70 lines). |
| [templates/index.html](templates/index.html) | The HTML page — a form on top, a list of messages below. Jinja2 fills in the messages. |
| [static/style.css](static/style.css) | Just CSS. Nothing clever. |

## Run it locally (Git Bash on Windows)

```bash
# from inside this folder:
python -m venv .venv
source .venv/Scripts/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Open <http://127.0.0.1:8000>. Submit the form. The page reloads with your message.

The first request creates `guestbook.db` next to `main.py`. Delete that file
to start over with an empty guestbook.

## Make it public (Render — free, no credit card)

Render is a hosting service. You push your code to GitHub, point Render at the
repo, and it gives you a public URL like `https://your-guestbook.onrender.com`.

### 1. Put the code on GitHub

```bash
git init
git add .
git commit -m "initial guestbook"
```

Then on github.com, click **New repository**, name it `guestbook` (or
whatever), leave it **public** or **private** — both work with Render's free
tier. Don't let GitHub add a README/`.gitignore` — you already have them.
GitHub will show you two commands to copy; they look like:

```bash
git remote add origin https://github.com/<your-username>/guestbook.git
git branch -M main
git push -u origin main
```

### 2. Deploy on Render

1. Sign up at <https://render.com> (GitHub login is easiest).
2. Click **New +** → **Web Service**.
3. Connect your GitHub account, pick the `guestbook` repo.
4. Fill in:
   - **Name:** anything (this becomes the URL: `name.onrender.com`)
   - **Region:** whichever is closest to your friends
   - **Branch:** `main`
   - **Runtime:** `Python 3`
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - **Instance type:** **Free**
5. Click **Create Web Service**. First deploy takes ~2–3 minutes.

When it says "Live", open the `.onrender.com` URL. Share it with your friends.

### 3. Push updates

Any commit you push to `main` triggers a fresh deploy automatically:

```bash
# edit some code...
git add .
git commit -m "what you changed"
git push
```

Watch the new build in Render's dashboard. Refresh the site after ~1 minute.

## Things that are intentionally simple (and why)

**One file (`main.py`)** — Splitting into `routes/`, `models/`, `db/` etc. is
useful when an app has 20 routes. With three, the splitting hurts more than
it helps; everything you need to understand the app is on one screen.

**No JavaScript** — The form submits with a plain HTML POST, the server
redirects to `/`, and the browser does a fresh GET. This is the "POST /
Redirect / GET" pattern, and it's how the web worked for years before SPAs.
Worth understanding before you reach for `fetch()` or React.

**SQLite** — A database that's just a file. Zero setup, zero ops. Good for
learning, and fine for tiny apps with a few users.

## Things to know before you outgrow this

- **Render free tier sleeps after 15 min of no traffic.** The first request
  after a sleep takes ~30 seconds to wake the app. Friends won't notice this
  during active use, but a "stale" link feels slow.
- **The SQLite file resets on every redeploy.** Render's free disk is
  ephemeral, so each `git push` wipes the guestbook. Fine for learning; not
  fine for a real app. The fix when you're ready: use Render's free Postgres
  add-on and swap the SQLite code for it.
- **There's no spam protection.** If you share the URL widely, expect at
  least one bot to dump junk in. Adding a simple CAPTCHA or rate limit is a
  good next exercise.
- **No moderation / no delete.** You can `sqlite3 guestbook.db` locally to
  clean up — but on Render the DB is server-side and ephemeral, so a redeploy
  is your "nuke it" button.

## Next learning steps

In rough order of difficulty:

1. Add a "no messages older than 30 days" filter to the `SELECT`.
2. Add a delete button protected by an env-var password.
3. Show messages newest-first with **and** show a total count.
4. Replace the page reload with `fetch()` + JSON — same backend, JS frontend.
5. Swap SQLite for Postgres so messages survive redeploys.
