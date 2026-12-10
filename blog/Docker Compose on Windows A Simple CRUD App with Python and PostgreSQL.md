# Docker Compose on Windows: A simple CRUD app with Python and PostgreSQL

Dec 10, 2026 · @Hemant Ramphul

In [part 1](<Dockerize a Python App on Windows A Step-by-Step Guide for Beginners.md>), you put a small Flask app into Docker. It was one container.

Real apps need to save data, so they use a database. Now you have two containers: your app and the database. **Docker Compose** starts them together with one command.

Three new words:

- **Service**: one part of your app, like `web` (your app) or `db` (the database). Each service runs in its own container.
- **Volume**: a place where Docker keeps data. The data stays safe when you delete the container.
- **CRUD**: Create, Read, Update, Delete. These are the four things most apps do with data.

## What you will build

A small notes app that saves notes in a **PostgreSQL** database. It has a dark web page, and these five URLs:

| Action         | Method | URL        |
| -------------- | ------ | ---------- |
| Create a note  | POST   | `/notes`   |
| Read all notes | GET    | `/notes`   |
| Read one note  | GET    | `/notes/1` |
| Update a note  | PUT    | `/notes/1` |
| Delete a note  | DELETE | `/notes/1` |

The full code is on GitHub: [hemantramphul/ramz-docker](https://github.com/hemantramphul/ramz-docker). This guide shows only the important parts.

The project looks like this:

```text
ramz-docker/
├── app.py            the "Hello" app from part 1 (no change)
├── crud.py           the notes: create, read, update, delete
├── static/           the web page (HTML, CSS, JavaScript)
├── requirements.txt  the Python libraries
├── Dockerfile        from part 1 (no change)
└── compose.yaml      starts the app and the database
```

## What you need

- Part 1 done.
- Docker Desktop, open and running. Docker Compose comes with it.

Check that Compose works:

```powershell
docker compose version
```

Note: Old guides write `docker-compose` (with a dash). The new command is `docker compose` (with a space).

## Step 1: Add the database library

Python needs a library to talk to PostgreSQL. Add **psycopg** to `requirements.txt`:

```text
flask==3.1.3
psycopg[binary]==3.3.10
```

## Step 2: Write the CRUD code

`crud.py` adds the notes URLs to the app from part 1. Here are the important parts.

**Connect to the database:**

```python
from app import app  # reuse the Flask app from part 1

def get_db():
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)
```

The address of the database is not in the code. It comes from `DATABASE_URL`, and Docker Compose gives it to the app (Step 3).

**Create a note:**

```python
@app.post("/notes")
def create_note():
    text = request.json["text"]
    with get_db() as conn:
        note = conn.execute("INSERT INTO notes (text) VALUES (%s) RETURNING *", (text,)).fetchone()
    return note, 201
```

- `with get_db() as conn:` opens a connection. At the end, it saves your changes and closes it.
- `%s` keeps your app safe. Never put the user's text straight into SQL. Psycopg adds it safely. This protects you from **SQL injection**.
- `RETURNING *` gives back the new note, with its `id`.
- `201` means "created".

The other four functions work the same way. Only the SQL changes:

| CRUD   | SQL      |
| ------ | -------- |
| Create | `INSERT` |
| Read   | `SELECT` |
| Update | `UPDATE` |
| Delete | `DELETE` |

The web page is in the `static` folder. It uses JavaScript `fetch()` to call the same URLs. `crud.py` shows it at `/ui`.

## Step 3: Create compose.yaml

This file is the heart of Docker Compose. It describes your two services:

```yaml
services:
  # Service 1: your Flask app
  web:
    build: .
    command: python crud.py
    ports:
      - "5000:5000"
    environment:
      DATABASE_URL: postgresql://ramz:secret@db:5432/ramz
    depends_on:
      db:
        condition: service_healthy

  # Service 2: the PostgreSQL database
  db:
    image: postgres:18-alpine
    environment:
      POSTGRES_USER: ramz
      POSTGRES_PASSWORD: secret
      POSTGRES_DB: ramz
    volumes:
      - db-data:/var/lib/postgresql
    healthcheck:
      test: ["CMD", "pg_isready", "-U", "ramz", "-d", "ramz"]
      interval: 2s
      retries: 10

volumes:
  db-data:
```

What it means:

- `build: .`: build your app from the Dockerfile, like `docker build` in part 1.
- `command: python crud.py`: start `crud.py` instead of `app.py`.
- `ports`: like `-p 5000:5000` in part 1.
- `image: postgres:18-alpine`: use the official PostgreSQL image. Nothing to install.
- `POSTGRES_...`: the user, password and database to create the first time.
- `volumes`: keep the database files in the `db-data` volume.
- `healthcheck` and `depends_on`: start the app only when the database is **ready**.

**How does the app find the database?** Look at the `@db` in `DATABASE_URL`. Compose puts the services in a private network, where each service is found by its name. So `db` means "the database container", like a contact name in your phone.

Note: YAML uses spaces, not tabs. Keep the same indentation.

## Step 4: Start everything

In the terminal, inside your project folder, type:

```powershell
docker compose up --build
```

The first time is slow, because Docker downloads PostgreSQL. Wait until you see:

```text
web-1  |  * Running on http://127.0.0.1:5000
```

Open http://localhost:5000/ui. Your notes app is ready!

## Step 5: Try the CRUD

**In the browser**, on http://localhost:5000/ui:

- Type a note and press **Add**. (Create)
- Your notes appear in the list. (Read)
- Click a note, change the text and press **Save**. (Update)
- Press **Delete**. (Delete)

**In PowerShell**, open a second terminal and use `Invoke-RestMethod`:

```powershell
$url = "http://localhost:5000/notes"

# Create
Invoke-RestMethod $url -Method Post -ContentType "application/json" -Body '{"text": "Buy milk"}'

# Read
Invoke-RestMethod $url

# Update
Invoke-RestMethod "$url/1" -Method Put -ContentType "application/json" -Body '{"text": "Buy bread"}'

# Delete
Invoke-RestMethod "$url/1" -Method Delete
```

Why not `curl.exe`, like in part 1? In Windows PowerShell, `curl.exe` breaks the quotes inside JSON. `Invoke-RestMethod` does not.

## Step 6: Your data is saved

Press **Ctrl + C** to stop. Then delete the containers and start new ones:

```powershell
docker compose down
docker compose up -d
```

Open http://localhost:5000/ui. Your notes are still there! The containers are new, but the data is in the volume.

To delete everything, also the data:

```powershell
docker compose down -v
```

Be careful: `-v` deletes all your notes.

## Useful commands

| Command                        | What it does                                    |
| ------------------------------ | ----------------------------------------------- |
| `docker compose up -d`         | Start everything in the background              |
| `docker compose up -d --build` | Build again, then start (after you change code) |
| `docker compose ps`            | Show the services                               |
| `docker compose logs web`      | Show what the app prints                        |
| `docker compose down`          | Delete the containers (keep the data)           |
| `docker compose down -v`       | Delete everything, also the data                |

You can also look inside the database:

```powershell
docker compose exec db psql -U ramz -d ramz -c "SELECT * FROM notes;"
```

## Troubleshooting

**"port is already allocated"**: another container uses port 5000. Maybe it's the one from part 1. Type `docker ps`, then `docker stop hello`.

**`OperationalError` in the logs**: the app cannot reach the database. Check that the service is called `db`, the same as in `DATABASE_URL`.

**You changed the password, but nothing changed**: PostgreSQL reads `POSTGRES_...` only the first time. Run `docker compose down -v` (this deletes your notes), then `docker compose up -d`.

**The page has no colors**: rebuild with `docker compose up --build`, then refresh the page.

**"docker is not recognized"**: see the Troubleshooting part in part 1.

## Tip: hide your password

Don't write passwords in `compose.yaml`. Put them in a `.env` file:

```text
POSTGRES_PASSWORD=secret
```

Then write `${POSTGRES_PASSWORD}` in `compose.yaml`. Compose reads `.env` by itself. Add `.env` to `.gitignore` and `.dockerignore`, so your password never goes to GitHub or into your image.

## Summary

Well done! You:

- added a PostgreSQL database to your app
- wrote a CRUD app with Flask
- started two containers with one command
- kept your data safe in a volume

Next, you can learn **GitHub Actions** to build your image automatically each time you push your code.
