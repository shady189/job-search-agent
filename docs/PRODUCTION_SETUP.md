# Production Deployment Guide
This guide outlines the steps to securely and reliably deploy the Job Search AI Agent to a production environment.

## 1. Prerequisites
- A Linux-based server (e.g., Ubuntu 22.04 LTS on AWS EC2, DigitalOcean, etc.).
- A registered Domain Name (optional, but recommended).
- **Gunicorn** (Production WSGI HTTP Server).
- **Nginx** (Reverse Proxy).

## 2. Server Preparation
SSH into your server and install the necessary system packages:
```bash
sudo apt update
sudo apt install python3-pip python3-venv nginx -y
```

## 3. Application Setup
1. Clone the repository into `/var/www/jobSearchAgent`.
2. Set up the virtual environment and install dependencies:
```bash
cd /var/www/jobSearchAgent
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn  # Install Gunicorn for production
```
3. Create the `.env` file and add your `OPENAI_API_KEY`.

## 4. Configure Gunicorn as a Systemd Service
To ensure the application runs continuously and restarts on reboot, create a Systemd service file.

1. Open a new service file:
```bash
sudo nano /etc/systemd/system/jobagent.service
```
2. Add the following configuration (adjust paths and user as necessary):
```ini
[Unit]
Description=Gunicorn instance to serve Job Search Agent
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/var/www/jobSearchAgent/backend
Environment="PATH=/var/www/jobSearchAgent/venv/bin"
ExecStart=/var/www/jobSearchAgent/venv/bin/gunicorn --workers 3 --bind 127.0.0.1:5001 app:app

[Install]
WantedBy=multi-user.target
```
3. Start and enable the service:
```bash
sudo systemctl start jobagent
sudo systemctl enable jobagent
```

## 5. Configure Nginx as a Reverse Proxy
Nginx will handle incoming HTTP requests and forward them to Gunicorn, while also correctly managing the long-lived SSE (Server-Sent Events) connections.

1. Create a new Nginx server block:
```bash
sudo nano /etc/nginx/sites-available/jobagent
```
2. Add the following configuration:
```nginx
server {
    listen 80;
    server_name your_domain_or_IP;

    location / {
        proxy_pass http://127.0.0.1:5001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    # CRITICAL: Configuration for Server-Sent Events (SSE)
    location /run-agent {
        proxy_pass http://127.0.0.1:5001/run-agent;
        proxy_set_header Connection '';
        proxy_http_version 1.1;
        chunked_transfer_encoding off;
        proxy_buffering off;
        proxy_cache off;
        proxy_read_timeout 24h;
    }
}
```
3. Enable the site and restart Nginx:
```bash
sudo ln -s /etc/nginx/sites-available/jobagent /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

## 6. Security Considerations
- **SSL/TLS**: Use `Certbot` to obtain a free SSL certificate from Let's Encrypt and secure the application over HTTPS.
- **File Permissions**: Ensure that the `backend/input` and `backend/output` directories have write permissions for the user running the Gunicorn process.
- **Rate Limiting**: Implement Nginx rate limiting to prevent abuse of the OpenAI API key.
