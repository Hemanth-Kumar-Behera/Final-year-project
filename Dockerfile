# 1. Start with a "base" that already has Python installed
FROM python:3.10-slim

# 2. Create a folder inside the mini-computer for our code
WORKDIR /app

# 3. Install "system" tools needed for AI/OCR (like Tesseract)
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    libgl1-mesa-glx \
    && rm -rf /var/lib/apt/lists/*

# 4. Copy your list of libraries and install them
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy the rest of your code into the container
COPY . .

# 6. (The actual startup command is handled in docker-compose)