# Dockerize a Python app on Windows: A step-by-step guide for beginners

A tiny Flask web app that runs in a Docker container and shows "Hello from Ramz!" at http://localhost:5000.

![Dockerize a Python App on Windows: A Step-by-Step Guide for Beginners](blog/images/image.png)

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and **running**
- `docker version` shows both a **Client** and a **Server** section

## 1. Build the image

```
docker build -t hello-ramz .
```

## 2. Run the container

```
docker run -p 5000:5000 hello-ramz
```

Open http://localhost:5000, then press `Ctrl + C` to stop.

After editing `app.py`, repeat steps 1 and 2.

## Part 2: Docker Compose

Want to add a database? [Docker Compose on Windows: A Simple CRUD App with Python and PostgreSQL](https://github.com/hemantramphul/ramz-docker/blob/docker-compose/blog/Docker%20Compose%20on%20Windows%20A%20Simple%20CRUD%20App%20with%20Python%20and%20PostgreSQL.md) runs this app with PostgreSQL and adds a notes app you can create, read, update and delete. The code is on the [`docker-compose` branch](https://github.com/hemantramphul/ramz-docker/tree/docker-compose).

## Troubleshooting (Windows)

### `docker : The term 'docker' is not recognized...`

Docker is installed, but your terminal can't find `docker.exe` on its PATH.

**The terminal was open before Docker was installed.** The installer updated PATH, but terminals that were already open keep the old value. Close and reopen the terminal. In VS Code, quit and reopen the whole app, because new terminal tabs copy VS Code's old environment.

Or refresh PATH in the current PowerShell window:

```powershell
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
```

**Docker isn't on PATH at all.** Find the folder that holds `docker.exe`:

| Install type | Folder                                                |
| ------------ | ----------------------------------------------------- |
| Per user     | `%LOCALAPPDATA%\Programs\DockerDesktop\resources\bin` |
| All users    | `C:\Program Files\Docker\Docker\resources\bin`        |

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
