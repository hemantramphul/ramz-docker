# Dockerize a Python App on Windows: A Step-by-Step Guide for Beginners

Have you ever heard "It works on my computer, but not on yours"? This happens when computers have different setups. For example, one has Python 3.12 and another has Python 3.9.

Docker solves this. It puts your app and everything it needs into one package. That package runs the same way on every computer.

Two words you will see a lot:

- **Image**: a package with your app and everything it needs.
- **Container**: a running copy of an image.

In this guide, you will put a small Python web app into Docker and run it on Windows.

## Why use Docker?

- **It runs the same everywhere.** Your laptop, a friend's PC or a cloud server: same result.
- **Others don't need to install anything.** No Python, no Flask. They only need Docker.
- **Your computer stays clean.** Libraries stay inside the container, not on your computer.
- **It is easy to share.** Upload your image once. Anyone can run it with one command.

## What you need

- **Docker Desktop**: download it from [docker.com](https://www.docker.com/products/docker-desktop/), install it and open it.
- **A code editor**, like VS Code.
- **A terminal**, like PowerShell.

You do not need to install Python. Docker brings it.

Check that Docker works. Open a new terminal and type:

```powershell
docker version
```

You should see two parts: **Client** and **Server**. Do you see "docker is not recognized"? Go to the Troubleshooting part near the end.

## Step 1: Create the app

Create a new folder and go into it:

```powershell
mkdir ramz-docker
cd ramz-docker
```

Create a file named `app.py` with this code:

```python
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Hello from Ramz!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
```

This is a small website with one page. The page shows "Hello from Ramz!".

Note: `host="0.0.0.0"` is important. Without it, you cannot open the app from outside the container.

Now create a file named `requirements.txt`. It lists the Python libraries the app needs:

```text
flask
```

## Step 2: Create the Dockerfile

A Dockerfile is like a recipe. It tells Docker how to build your image.

Create a file named `Dockerfile`. It has no extension (not .txt). Add this:

```dockerfile
# 1. Start from an image that already has Python
FROM python:3.12-slim

# 2. Make a folder inside the container and work there
WORKDIR /app

# 3. Copy the list of libraries and install them
COPY requirements.txt .
RUN pip install -r requirements.txt

# 4. Copy the rest of your code
COPY . .

# 5. Tell Docker the app uses port 5000
EXPOSE 5000

# 6. Command that runs when the container starts
CMD ["python", "app.py"]
```

What each line does:

- `FROM python:3.12-slim`: start from a small image that already has Python.
- `WORKDIR /app`: create a folder called /app in the container and work inside it.
- `COPY requirements.txt .`: copy the list of libraries into the container.
- `RUN pip install -r requirements.txt`: install the libraries (here, Flask).
- `COPY . .`: copy all your project files into the container.
- `EXPOSE 5000`: say that the app uses port 5000.
- `CMD ["python", "app.py"]`: the command that starts the app.

Tip: Notepad can save the file as `Dockerfile.txt` by mistake. To check, open File Explorer and click View > Show > File name extensions.

## Step 3: Build the image

Your folder now has three files: `app.py`, `requirements.txt` and `Dockerfile`.

In the terminal, inside this folder, type:

```powershell
docker build -t hello-ramz .
```

- `-t hello-ramz` gives your image a name.
- The `.` at the end means "use this folder".

The first build is slow because Docker downloads Python. The next builds are much faster.

## Step 4: Run the app

Start a container from your image:

```powershell
docker run -p 5000:5000 hello-ramz
```

`-p 5000:5000` connects port 5000 on your computer to port 5000 in the container.

Open your browser and go to http://localhost:5000. You should see **Hello from Ramz!**

You can also test it in a second terminal:

```powershell
curl.exe http://localhost:5000
```

Type `curl.exe`, not `curl`. In PowerShell, `curl` is a different command.

To stop the app, press **Ctrl + C** in the first terminal.

Did you change your code? Do Step 3 and Step 4 again. Docker does not see your changes until you build again.

## Step 5: Manage the container

You can run the container in the background. Then your terminal stays free:

```powershell
docker run -d --name hello -p 5000:5000 hello-ramz
```

- `-d` means "run in the background".
- `--name hello` gives the container a short name.

Useful commands:

| Command              | What it does                 |
| -------------------- | ---------------------------- |
| `docker ps`          | Show running containers      |
| `docker logs hello`  | Show what the app prints     |
| `docker stop hello`  | Stop the container           |
| `docker start hello` | Start it again               |
| `docker rm hello`    | Delete the stopped container |

Error "name already in use"? Stop and delete the old container first: `docker stop hello`, then `docker rm hello`.

## Step 6: Share it on Docker Hub (optional)

Docker Hub is a free website for sharing images. When your image is there, anyone can run your app.

1. Create a free account at [hub.docker.com](https://hub.docker.com/).
2. Log in from the terminal:

```powershell
docker login
```

3. Give your image a new name that starts with your username. Then upload it. Change `yourname` to your Docker Hub username:

```powershell
docker tag hello-ramz yourname/hello-ramz
docker push yourname/hello-ramz
```

Now anyone with Docker can run your app:

```powershell
docker run -p 5000:5000 yourname/hello-ramz
```

## Troubleshooting: "docker is not recognized"

On Windows, you may see this error:

```text
docker : The term 'docker' is not recognized as the name of a cmdlet...
```

This means Docker is installed, but your terminal cannot find it. Windows uses a list of folders called **PATH** to find programs. A terminal reads this list only when it opens.

**Fix 1: Open a new terminal.** Your terminal was probably open before you installed Docker. Close it and open a new one. In VS Code, close VS Code completely and open it again.

**Fix 2: Add Docker to PATH.** If Fix 1 does not work, run this once in PowerShell:

```powershell
$bin = "$env:LOCALAPPDATA\Programs\DockerDesktop\resources\bin"
[Environment]::SetEnvironmentVariable('Path', [Environment]::GetEnvironmentVariable('Path','User') + ";$bin", 'User')
```

Then open a new terminal. If Docker is installed for all users, use this folder instead: `C:\Program Files\Docker\Docker\resources\bin`.

Fix 2 also fixes this error:

```text
error getting credentials - err: exec: "docker-credential-desktop": executable file not found in %PATH%
```

**Server error in `docker version`?** Docker Desktop is not running. Open it and wait until it is ready.

## Tips for better images

Your app works. These three tips make it better.

**1. Add a `.dockerignore` file.** `COPY . .` copies everything in your folder. A `.dockerignore` file lists the files Docker should skip:

```text
.git
.venv
.vscode
__pycache__
*.pyc
```

**2. Choose an exact library version.** If you write only `flask`, Docker installs the newest version each time. Write the exact version, so every build is the same:

```text
flask==3.1.3
```

**3. Use a real web server.** Flask's own server is only for testing. For a real website, use **gunicorn**. Add `gunicorn` to `requirements.txt`. Then change the last line of the Dockerfile:

```dockerfile
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

`app:app` means "the `app` object in the file `app.py`".

## Get the code

The full code of this guide is on GitHub: [hemantramphul/ramz-docker](https://github.com/hemantramphul/ramz-docker).

```powershell
git clone https://github.com/hemantramphul/ramz-docker.git
cd ramz-docker
docker build -t hello-ramz .
docker run -p 5000:5000 hello-ramz
```

## Summary

Well done! You:

- wrote a small Flask app
- wrote a Dockerfile
- built an image
- ran it as a container
- learned to manage it, share it and fix the PATH error

You can use the same steps for any Python web app. Next, you can learn **[Docker Compose](https://github.com/hemantramphul/ramz-docker/blob/docker-compose/blog/Docker%20Compose%20on%20Windows%20A%20Simple%20CRUD%20App%20with%20Python%20and%20PostgreSQL.md)** to run your app with a database.
