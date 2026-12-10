# hello-ramz

A tiny Flask web app in Docker, in two parts:

1. **Hello app** (`app.py`): one container that shows "Hello from Ramz!" at http://localhost:5000.
2. **Notes CRUD app** (`crud.py`): the same app plus a notes API backed by PostgreSQL, started with Docker Compose.

Beginner guides for each part are in [blog/](blog/).

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and **running**
- `docker version` shows both a **Client** and a **Server** section

## Part 1: Hello app

### 1. Build the image

```
docker build -t hello-ramz .
```

### 2. Run the container

```
docker run -p 5000:5000 hello-ramz
```

Open http://localhost:5000, then press `Ctrl + C` to stop.

After editing `app.py`, repeat steps 1 and 2.

## Part 2: Notes CRUD app with Docker Compose

[compose.yaml](compose.yaml) runs two services:

- `web`: this image, started with `python crud.py`
- `db`: `postgres:18-alpine`, with its data in the `db-data` volume

`web` waits until the database passes its health check.

### Start

```
docker compose up --build
```

Open http://localhost:5000/ui to add, edit and delete notes in the browser. The dark-mode page lives in [static/](static/): `notes.html`, `css/style.css`, and `js/notes.js`, which calls the API below with `fetch()`.

The raw JSON is at http://localhost:5000/notes. It shows `[]` until you add a note.

### API

| Action | Method | URL | Body |
| --- | --- | --- | --- |
| Create | POST | `/notes` | `{"text": "..."}` |
| List all | GET | `/notes` | |
| Get one | GET | `/notes/<id>` | |
| Update | PUT | `/notes/<id>` | `{"text": "..."}` |
| Delete | DELETE | `/notes/<id>` | |

From PowerShell:

```powershell
$url = "http://localhost:5000/notes"
Invoke-RestMethod $url -Method Post -ContentType "application/json" -Body '{"text": "Buy milk"}'
Invoke-RestMethod $url
Invoke-RestMethod "$url/1" -Method Put -ContentType "application/json" -Body '{"text": "Buy milk and bread"}'
Invoke-RestMethod "$url/1" -Method Delete
```

Use `Invoke-RestMethod` rather than `curl.exe` for JSON bodies. Windows PowerShell strips the inner double quotes from `curl.exe` arguments, and the app returns 400.

### Inspect the database

```
docker compose exec db psql -U ramz -d ramz -c "SELECT * FROM notes;"
```

### Stop

| Command | Containers | Data |
| --- | --- | --- |
| `docker compose down` | removed | kept |
| `docker compose down -v` | removed | **deleted** |

After editing `crud.py`, run `docker compose up -d --build`.

The database user, password and name are only applied when the volume is empty. If you change them in `compose.yaml`, run `docker compose down -v` first.

## Troubleshooting (Windows)

### `docker : The term 'docker' is not recognized...`

Docker is installed, but your terminal can't find `docker.exe` on its PATH.

**The terminal was open before Docker was installed.** The installer updated PATH, but terminals that were already open keep the old value. Close and reopen the terminal. In VS Code, quit and reopen the whole app, because new terminal tabs copy VS Code's old environment.

Or refresh PATH in the current PowerShell window:

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
```

**Docker isn't on PATH at all.** Find the folder that holds `docker.exe`:

| Install type | Folder |
| --- | --- |
| Per user | `%LOCALAPPDATA%\Programs\DockerDesktop\resources\bin` |
| All users | `C:\Program Files\Docker\Docker\resources\bin` |

```powershell
Test-Path "$env:LOCALAPPDATA\Programs\DockerDesktop\resources\bin\docker.exe"
Test-Path "C:\Program Files\Docker\Docker\resources\bin\docker.exe"
```

Add that folder to your user PATH permanently, then open a new terminal:

```powershell
$bin = "$env:LOCALAPPDATA\Programs\DockerDesktop\resources\bin"   # or the Program Files folder
$userPath = [Environment]::GetEnvironmentVariable('Path','User')
if (($userPath -split ';') -notcontains $bin) {
    [Environment]::SetEnvironmentVariable('Path', "$userPath;$bin", 'User')
}
```

Don't use `setx PATH "%PATH%;..."`. It truncates PATH at 1024 characters and copies the system PATH into your user PATH.

### `docker-credential-desktop: executable file not found in %PATH%`

Same cause. Docker's credential helper is in the same `resources\bin` folder, so fixing PATH as above fixes this too.

### `docker version` shows the Client but errors on the Server

Docker Desktop isn't running. Start it from the Start menu and wait until the engine is running.

### `port is already allocated`

Something else is using port 5000, often the Part 1 container. Find it with `docker ps` and stop it with `docker stop <name>`.

### `KeyError: 'DATABASE_URL'`

`crud.py` was started outside Compose. It gets `DATABASE_URL` from `compose.yaml`, so start it with `docker compose up`.
