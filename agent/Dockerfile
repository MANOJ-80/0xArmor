FROM python:3.11-slim

# Install system tools to simulate a real node
RUN apt-get update && apt-get install -y \
    curl \
    openssh-server \
    sudo \
    nano \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Ensure hardening scripts are executable
RUN chmod +x hardening/*.sh

CMD ["python", "agent.py"]
