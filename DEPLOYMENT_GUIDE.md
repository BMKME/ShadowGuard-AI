# ShadowGuard Deployment Guide

## Overview

This guide provides step-by-step instructions for deploying the ShadowGuard Enterprise AI Security Platform in various environments, from development to production.

## Prerequisites

### System Requirements
- **Operating System**: Linux (Ubuntu 20.04+ recommended), macOS, or Windows with WSL2
- **Python**: Version 3.11 or higher
- **Node.js**: Version 18 or higher
- **Memory**: Minimum 4GB RAM (8GB+ recommended for production)
- **Storage**: Minimum 10GB free space
- **Network**: HTTPS-capable domain for production deployment

### Required Accounts and Services
- **Skrill Merchant Account**: For payment processing
- **Domain Name**: For production deployment
- **SSL Certificate**: For HTTPS (Let's Encrypt recommended)
- **Email Service**: For notifications (optional)

## Development Environment Setup

### 1. Clone and Setup Project



```bash
# Clone the repository
git clone <repository-url>
cd shadowguard

# Copy environment configuration
cp .env.example .env
# Edit .env with your configuration values
```

### 2. Backend Setup

Navigate to the backend directory and set up the Python environment:

```bash
cd shadowguard-backend

# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize the database
python src/main.py
# Press Ctrl+C after seeing "Debugger is active!"
```

### 3. Frontend Setup

Open a new terminal and navigate to the frontend directory:

```bash
cd shadowguard-frontend

# Install dependencies
pnpm install

# Start development server
pnpm run dev --host
```

### 4. Development Testing

With both servers running, access the application:
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:5000/api

## Production Deployment

### Option 1: Manual Server Deployment

#### Server Preparation

Prepare your production server with the necessary dependencies:

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install Python, Node.js, and other dependencies
sudo apt install python3 python3-pip python3-venv nodejs npm nginx certbot python3-certbot-nginx -y

# Install pnpm globally
sudo npm install -g pnpm

# Create application user
sudo useradd -m -s /bin/bash shadowguard
sudo usermod -aG sudo shadowguard
```

#### Application Deployment

Deploy the application files and configure the environment:

```bash
# Switch to application user
sudo su - shadowguard

# Clone repository
git clone <repository-url>
cd shadowguard

# Setup backend
cd shadowguard-backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install gunicorn  # Production WSGI server

# Setup frontend
cd ../shadowguard-frontend
pnpm install
pnpm run build

# Copy built frontend to backend static directory
cp -r dist/* ../shadowguard-backend/src/static/
```

#### Environment Configuration

Create and configure the production environment file:

```bash
# Copy and edit environment configuration
cp .env.example .env
nano .env  # Configure with production values
```

Ensure your production `.env` file includes:
```env
SECRET_KEY=your-secure-random-secret-key
FLASK_ENV=production
FLASK_DEBUG=False
SKRILL_MERCHANT_EMAIL=your-production-merchant-email
SKRILL_API_PASSWORD=your-production-api-password
# ... other production configurations
```

#### Process Management

Create systemd service files for automatic startup and management:

```bash
# Create backend service
sudo nano /etc/systemd/system/shadowguard-backend.service
```

Add the following content:
```ini
[Unit]
Description=ShadowGuard Backend
After=network.target

[Service]
User=shadowguard
Group=shadowguard
WorkingDirectory=/home/shadowguard/shadowguard/shadowguard-backend
Environment=PATH=/home/shadowguard/shadowguard/shadowguard-backend/venv/bin
ExecStart=/home/shadowguard/shadowguard/shadowguard-backend/venv/bin/gunicorn --workers 3 --bind 0.0.0.0:5000 src.main:app
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start the service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable shadowguard-backend
sudo systemctl start shadowguard-backend
sudo systemctl status shadowguard-backend
```

#### Web Server Configuration

Configure Nginx as a reverse proxy:

```bash
sudo nano /etc/nginx/sites-available/shadowguard
```

Add the following configuration:
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
}
```

Enable the site and restart Nginx:
```bash
sudo ln -s /etc/nginx/sites-available/shadowguard /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### SSL Certificate Setup

Secure your deployment with Let's Encrypt SSL:

```bash
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

### Option 2: Docker Deployment

#### Docker Configuration

Create Docker configuration files for containerized deployment:

```dockerfile
# Dockerfile for backend
FROM python:3.11-slim

WORKDIR /app
COPY shadowguard-backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY shadowguard-backend/ .
COPY shadowguard-frontend/dist/ src/static/

EXPOSE 5000
CMD ["gunicorn", "--workers", "3", "--bind", "0.0.0.0:5000", "src.main:app"]
```

Create a Docker Compose configuration:

```yaml
# docker-compose.yml
version: '3.8'

services:
  shadowguard:
    build: .
    ports:
      - "5000:5000"
    environment:
      - SECRET_KEY=${SECRET_KEY}
      - SKRILL_MERCHANT_EMAIL=${SKRILL_MERCHANT_EMAIL}
      - SKRILL_API_PASSWORD=${SKRILL_API_PASSWORD}
    volumes:
      - ./data:/app/data
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - shadowguard
    restart: unless-stopped
```

Deploy with Docker Compose:
```bash
docker-compose up -d
```

## Environment Configuration

### Required Environment Variables

Configure the following variables in your `.env` file:

**Flask Configuration**
- `SECRET_KEY`: Secure random key for session management
- `FLASK_ENV`: Set to 'production' for production deployment
- `FLASK_DEBUG`: Set to 'False' for production

**Skrill Payment Configuration**
- `SKRILL_MERCHANT_EMAIL`: Your Skrill merchant account email
- `SKRILL_MERCHANT_ID`: Your Skrill merchant ID
- `SKRILL_API_PASSWORD`: Your Skrill API password
- `SKRILL_SECRET_WORD`: Secret word for webhook verification

**Security Configuration**
- `CORS_ORIGINS`: Allowed origins for CORS (production domain)
- `JWT_SECRET_KEY`: Secret key for JWT token generation

### Database Configuration

The application uses SQLite by default, which is suitable for small to medium deployments. For larger deployments, consider PostgreSQL:

```bash
# Install PostgreSQL
sudo apt install postgresql postgresql-contrib

# Create database and user
sudo -u postgres createdb shadowguard
sudo -u postgres createuser shadowguard_user

# Update .env file
DATABASE_URL=postgresql://shadowguard_user:password@localhost/shadowguard
```

## Security Considerations

### Production Security Checklist

Ensure the following security measures are implemented:

**Server Security**
- Keep the operating system and all packages updated
- Configure firewall to allow only necessary ports (80, 443, 22)
- Disable root SSH access and use key-based authentication
- Implement fail2ban for intrusion prevention
- Regular security audits and vulnerability scanning

**Application Security**
- Use strong, unique secret keys for all configuration
- Enable HTTPS with valid SSL certificates
- Implement rate limiting to prevent abuse
- Regular backup of database and configuration files
- Monitor application logs for suspicious activity

**Payment Security**
- Verify Skrill webhook signatures
- Use HTTPS for all payment-related communications
- Implement proper error handling without exposing sensitive information
- Regular review of payment transaction logs
- Compliance with PCI DSS requirements

### Monitoring and Logging

Implement comprehensive monitoring for production deployments:

```bash
# Install monitoring tools
sudo apt install htop iotop nethogs

# Configure log rotation
sudo nano /etc/logrotate.d/shadowguard
```

Add log rotation configuration:
```
/home/shadowguard/shadowguard/logs/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 shadowguard shadowguard
}
```

## Backup and Recovery

### Database Backup

Implement regular database backups:

```bash
# Create backup script
nano /home/shadowguard/backup_db.sh
```

Add backup script content:
```bash
#!/bin/bash
BACKUP_DIR="/home/shadowguard/backups"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p $BACKUP_DIR
cp /home/shadowguard/shadowguard/shadowguard-backend/src/database/app.db $BACKUP_DIR/shadowguard_$DATE.db
find $BACKUP_DIR -name "shadowguard_*.db" -mtime +7 -delete
```

Make executable and add to crontab:
```bash
chmod +x /home/shadowguard/backup_db.sh
crontab -e
# Add: 0 2 * * * /home/shadowguard/backup_db.sh
```

### Configuration Backup

Regularly backup configuration files and environment settings:

```bash
# Create configuration backup
tar -czf shadowguard_config_$(date +%Y%m%d).tar.gz .env nginx.conf
```

## Troubleshooting

### Common Issues and Solutions

**Application Won't Start**
- Check environment variables are properly set
- Verify Python virtual environment is activated
- Review application logs for error messages
- Ensure all dependencies are installed

**Payment Integration Issues**
- Verify Skrill credentials are correct
- Check webhook URL is accessible from Skrill servers
- Review payment transaction logs
- Test with Skrill sandbox environment first

**Performance Issues**
- Monitor system resources (CPU, memory, disk)
- Optimize database queries and indexes
- Implement caching where appropriate
- Consider horizontal scaling for high traffic

### Log Analysis

Monitor application logs for issues:

```bash
# View application logs
sudo journalctl -u shadowguard-backend -f

# View Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

## Scaling Considerations

### Horizontal Scaling

For high-traffic deployments, consider implementing:

**Load Balancing**
- Use multiple application instances behind a load balancer
- Implement session affinity or external session storage
- Database connection pooling and read replicas

**Caching**
- Implement Redis for session storage and caching
- Use CDN for static assets
- Database query result caching

**Monitoring**
- Application performance monitoring (APM)
- Real-time alerting for system issues
- Capacity planning and auto-scaling

## Support and Maintenance

### Regular Maintenance Tasks

Perform the following maintenance tasks regularly:

**Daily**
- Monitor system health and performance
- Review application logs for errors
- Check backup completion status

**Weekly**
- Update system packages and security patches
- Review security logs and access patterns
- Test backup restoration procedures

**Monthly**
- Security vulnerability assessment
- Performance optimization review
- Capacity planning and resource utilization analysis

### Getting Help

For support and assistance:
- Review application logs and error messages
- Check the troubleshooting section in this guide
- Consult the security testing report for known issues
- Contact technical support for enterprise customers

---

This deployment guide provides comprehensive instructions for deploying ShadowGuard in various environments. Follow the security recommendations and best practices to ensure a secure and reliable deployment.

