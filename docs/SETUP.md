# Setup Guide

## Prerequisites

- **Python** 3.8 or higher
- **pip** or **conda** package manager
- **Git** for version control
- Access to downstream systems (optional)
- Email service for notifications (optional)

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/hr-automation-workflow.git
cd hr-automation-workflow
```

### 2. Create Virtual Environment

**Using venv (Recommended):**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

**Using conda:**
```bash
conda create -n hr-workflow python=3.9
conda activate hr-workflow
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the environment template:
```bash
cp .env.example .env
```

Edit `.env` with your configuration:
```bash
# Edit with your favorite editor
vim .env
# or
code .env  # VS Code
```

Required settings:
```env
APP_ENV=development
API_KEY=your_api_key_here
SMTP_SERVER=smtp.gmail.com
SMTP_USER=your_email@example.com
SMTP_PASSWORD=your_app_password
```

### 5. Initialize Database

For SQLite (default):
```bash
mkdir -p data
python -c "from src.workflow_manager import WorkflowManager; print('Database ready')"
```

For PostgreSQL:
```bash
createdb hr_workflow
export DATABASE_URL="postgresql://user:password@localhost/hr_workflow"
python -c "from src.workflow_manager import WorkflowManager; print('Database ready')"
```

### 6. Create Directories

```bash
mkdir -p logs documents templates config/local
touch logs/.gitkeep
```

## Running the Application

### Development Server

```bash
python -m src.workflow_manager
```

Or using Flask development server:
```bash
pip install Flask Flask-RESTful
python app.py
```

### Production Server

Using Gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

Using uWSGI:
```bash
pip install uwsgi
uwsgi --http :5000 --wsgi-file app.py --callable app
```

## Configuration

### Main Configuration

Edit `config/config.yaml`:
```yaml
workflow:
  intake_enabled: true
  auto_escalate_days: 5

approval:
  require_manager: true
  require_compliance: true

integration:
  api_enabled: true
  api_port: 5000
```

### Approval Rules

Edit `config/approval_rules.yaml` to customize approval workflows:
```yaml
approval_rules:
  role_change:
    require_manager_approval: true
    require_compliance_for_roles:
      - "Security Admin"
      - "System Administrator"
```

### Email Configuration

Set up SMTP in `.env`:
```env
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
FROM_EMAIL=notifications@example.com
```

For Gmail, enable "Less secure app access" or use an app-specific password.

## Testing

### Run All Tests

```bash
pytest
```

### Run Specific Test File

```bash
pytest tests/test_workflow.py -v
```

### Run with Coverage

```bash
pytest --cov=src --cov-report=html tests/
```

### Run Integration Tests

```bash
pytest tests/ -m integration
```

## Database Setup

### SQLite (Default)

No additional setup needed. Database file created at `./data/workflow.db`

### PostgreSQL

1. Install PostgreSQL
2. Create database:
   ```bash
   createdb hr_workflow
   ```
3. Update `.env`:
   ```env
   DB_TYPE=postgresql
   DATABASE_URL=postgresql://user:password@localhost/hr_workflow
   ```

### MySQL

1. Install MySQL
2. Create database:
   ```bash
   mysql -u root -p
   > CREATE DATABASE hr_workflow;
   ```
3. Update `.env`:
   ```env
   DB_TYPE=mysql
   DATABASE_URL=mysql+pymysql://user:password@localhost/hr_workflow
   ```

## API Key Generation

Generate a secure API key:

```python
import secrets
api_key = secrets.token_urlsafe(32)
print(api_key)
```

Store in `.env`:
```env
API_KEY=your_generated_key_here
```

## Logging Configuration

### Change Log Level

In `config/config.yaml`:
```yaml
audit:
  log_level: "DEBUG"  # Options: DEBUG, INFO, WARNING, ERROR, CRITICAL
```

### Log File Location

Logs are stored in `./logs/` directory:
- `audit.log` - Main audit trail
- `application.log` - Application events
- `api.log` - API activity

## Integration Setup

### Connect to Downstream Systems

Update `.env` with system URLs and credentials:

```env
# User Management System
USER_MGMT_URL=https://usermgmt.example.com
USER_MGMT_API_KEY=api_key_here

# Access Control System
ACCESS_CTRL_URL=https://accessctrl.example.com
ACCESS_CTRL_API_KEY=api_key_here

# Payroll System (optional)
PAYROLL_URL=https://payroll.example.com
PAYROLL_API_KEY=api_key_here
```

### Webhook Configuration

Set up webhook receiver URL in `.env`:
```env
ENABLE_WEBHOOKS=true
WEBHOOK_URL=https://your-domain.com/webhooks
WEBHOOK_SECRET=your_webhook_secret
```

## Google Sheets Integration (Optional)

For Google Sheets integration:

1. Create Google Cloud project
2. Enable Sheets API and Drive API
3. Create service account with JSON key
4. Place key file at `config/google_credentials.json`
5. Update `.env`:
   ```env
   GOOGLE_SHEETS_ID=your_sheet_id
   GOOGLE_CREDENTIALS_PATH=config/google_credentials.json
   ```

## Troubleshooting

### Import Errors

```bash
# Ensure you're in the virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Reinstall dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### Database Connection Errors

```bash
# Check database URL
echo $DATABASE_URL  # or echo %DATABASE_URL% on Windows

# Test connection
python -c "import sqlalchemy; print(sqlalchemy.__version__)"
```

### Port Already in Use

```bash
# Change port in .env
API_PORT=5001

# Or kill existing process (Linux/Mac)
lsof -i :5000
kill -9 <PID>
```

### Email Not Sending

```bash
# Test SMTP configuration
python -c "
import smtplib
server = smtplib.SMTP('smtp.gmail.com', 587)
server.starttls()
server.login('your_email@gmail.com', 'your_password')
print('SMTP connection successful')
"
```

## Development Setup

### Install Development Tools

```bash
pip install -r requirements-dev.txt
```

### Pre-commit Hooks

```bash
pre-commit install
pre-commit run --all-files
```

### Code Formatting

```bash
# Format code
black src/ tests/

# Check formatting
flake8 src/ tests/
```

### Type Checking

```bash
mypy src/
```

## Docker Setup (Optional)

### Build Docker Image

```bash
docker build -t hr-automation-workflow .
```

### Run Container

```bash
docker run -p 5000:5000 \
  -e API_KEY=your_api_key \
  -e SMTP_SERVER=smtp.gmail.com \
  hr-automation-workflow
```

## Monitoring and Logs

### View Real-time Logs

```bash
# Tail main log file
tail -f logs/audit.log

# Follow with timestamps
tail -f logs/audit.log | grep "$(date +%Y-%m-%d)"
```

### Log Rotation

Logs are automatically rotated daily. Configure in `config/config.yaml`:
```yaml
audit:
  log_level: INFO
  retention_days: 365
```

## Performance Tuning

### Database Optimization

For PostgreSQL:
```sql
-- Create indexes
CREATE INDEX idx_workflow_status ON workflows(status);
CREATE INDEX idx_audit_timestamp ON audit_logs(timestamp);
```

### Caching

Configure Redis in `.env`:
```env
REDIS_URL=redis://localhost:6379/0
CACHE_TTL=3600
```

## Security Hardening

### Enable HTTPS

Update `config/config.yaml`:
```yaml
security:
  enable_https: true
  ssl_cert_path: /path/to/cert.pem
  ssl_key_path: /path/to/key.pem
```

### Enable MFA

```env
ENABLE_MFA=true
MFA_PROVIDER=google_authenticator
```

### IP Whitelisting

```env
WHITELIST_ENABLED=true
ALLOWED_IPS=192.168.1.0/24,10.0.0.0/8
```

## Backup and Recovery

### Backup Database

```bash
# SQLite
cp data/workflow.db data/workflow.backup.db

# PostgreSQL
pg_dump hr_workflow > backup_hr_workflow.sql

# MySQL
mysqldump -u root -p hr_workflow > backup_hr_workflow.sql
```

### Restore from Backup

```bash
# PostgreSQL
psql hr_workflow < backup_hr_workflow.sql

# MySQL
mysql -u root -p hr_workflow < backup_hr_workflow.sql
```

## Next Steps

1. Review [ARCHITECTURE.md](ARCHITECTURE.md) for system design
2. Check [APPROVAL_RULES.md](APPROVAL_RULES.md) for customizing approval logic
3. Read [API_GUIDE.md](API_GUIDE.md) for API integration
4. Configure approval rules for your organization
5. Test with sample requests
6. Deploy to production

## Support

For issues or questions:
- Check [README.md](../README.md)
- Review logs in `./logs/`
- See troubleshooting section above
- Open GitHub issue

---

**Last Updated:** January 2025
**Setup Version:** 1.0.0
