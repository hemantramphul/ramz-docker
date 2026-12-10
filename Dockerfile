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