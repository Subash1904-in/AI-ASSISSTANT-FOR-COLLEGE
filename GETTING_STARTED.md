# Getting Started with Virtual AI Receptionist

This guide will help you set up and run the Virtual AI Receptionist system on your local machine for development.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.11 or higher** - [Download](https://www.python.org/downloads/)
- **Node.js 18 or higher** - [Download](https://nodejs.org/)
- **PostgreSQL 15** - [Download](https://www.postgresql.org/download/)
- **Redis 7** - [Download](https://redis.io/download/)
- **Git** - [Download](https://git-scm.com/)
- **Docker & Docker Compose** (optional but recommended) - [Download](https://www.docker.com/)

### API Keys Required

You'll need the following API keys:

1. **OpenAI API Key** - Get from [OpenAI Platform](https://platform.openai.com/api-keys)
2. **AWS Account** (optional for S3 storage) - [AWS Console](https://aws.amazon.com/)
3. **Firebase Project** (optional for Firestore) - [Firebase Console](https://console.firebase.google.com/)

---

## 🚀 Quick Start (Using Docker)

The easiest way to get started is using Docker Compose:

### Step 1: Clone the Repository

```bash
cd "C:\Users\ssuba\AI Assisstant for college\virtual-ai-receptionist"
```

### Step 2: Set Up Environment Variables

```powershell
# Copy the example environment file
Copy-Item .env.example .env

# Edit .env and add your API keys
notepad .env
```

**Required changes in `.env`:**
- Set `OPENAI_API_KEY` to your OpenAI API key
- Set `SECRET_KEY` to a random string (use `openssl rand -hex 32` to generate)
- Set `JWT_SECRET_KEY` to a different random string
- Set `POSTGRES_PASSWORD` to a secure password

### Step 3: Start Services with Docker

```powershell
# Start PostgreSQL and Redis
docker-compose up -d postgres redis

# Wait for databases to be ready (about 10 seconds)
Start-Sleep -Seconds 10

# Start the backend
docker-compose up -d backend

# View logs
docker-compose logs -f backend
```

### Step 4: Access the Application

- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## 🛠️ Manual Setup (Without Docker)

If you prefer to run services locally without Docker:

### Step 1: Set Up PostgreSQL

```powershell
# Create database (run in psql or pgAdmin)
createdb -U postgres college_receptionist

# Or using psql:
psql -U postgres
CREATE DATABASE college_receptionist;
\q
```

### Step 2: Set Up Redis

```powershell
# Start Redis (if installed via installer, it should already be running)
# Check if Redis is running:
redis-cli ping
# Should return: PONG
```

### Step 3: Set Up Python Backend

```powershell
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
Copy-Item ..\.env.example ..\.env
# Edit .env with your settings

# Run database migrations
alembic upgrade head

# Start the backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend should now be running at http://localhost:8000

### Step 4: Test the Backend

Open a new PowerShell window and test:

```powershell
# Test health endpoint
Invoke-RestMethod -Uri http://localhost:8000/health

# Test query endpoint
$body = @{
    query = "Where is the library?"
    locale = "en_IN"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8000/api/v1/ask/ -Method POST -Body $body -ContentType "application/json"
```

---

## 📁 Project Structure Overview

```
virtual-ai-receptionist/
├── backend/               # FastAPI backend
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── core/         # Core utilities (config, auth, db)
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # Business logic (to be implemented)
│   │   └── main.py       # Application entry point
│   ├── alembic/          # Database migrations
│   └── requirements.txt  # Python dependencies
│
├── admin-dashboard/      # React admin UI (to be created)
├── kiosk-app/           # Electron kiosk app (to be created)
├── scraper/             # Web scraper (to be created)
├── navigation/          # Navigation module (to be created)
│
├── .env                 # Environment variables (create from .env.example)
├── docker-compose.yml   # Docker services configuration
└── README.md           # Project documentation
```

---

## 🔑 Environment Variables Explained

Key variables you need to configure:

### Application Settings
```
ENVIRONMENT=development        # development, staging, or production
DEBUG=True                    # Enable debug mode
SECRET_KEY=<random-string>    # App secret (generate with: openssl rand -hex 32)
```

### Database
```
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=college_receptionist
POSTGRES_USER=postgres
POSTGRES_PASSWORD=<your-password>
```

### AI Configuration
```
OPENAI_API_KEY=sk-...        # Your OpenAI API key
OPENAI_MODEL=gpt-4-turbo-preview
OPENAI_TEMPERATURE=0.7
```

### Authentication
```
JWT_SECRET_KEY=<random-string>  # JWT signing key (different from SECRET_KEY)
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## 🧪 Testing the API

### Using the Interactive Docs

1. Open http://localhost:8000/docs in your browser
2. You'll see the Swagger UI with all available endpoints
3. Click on any endpoint to test it directly

### Using curl (PowerShell)

```powershell
# Test query endpoint
curl http://localhost:8000/api/v1/ask/ `
  -Method POST `
  -Headers @{"Content-Type"="application/json"} `
  -Body '{"query": "Where is the AI lab?", "locale": "en_IN"}'

# Get query suggestions
curl http://localhost:8000/api/v1/ask/suggestions

# Get kiosk configuration
curl "http://localhost:8000/api/v1/kiosk/config?kiosk_id=main_gate"
```

---

## 📝 Next Steps

Now that your backend is running, here's what to do next:

### 1. **Populate the Database**

Create initial data for testing:

```powershell
# TODO: We'll create a seed script for this
# For now, you can use the API docs to create data manually
```

### 2. **Set Up Admin Dashboard**

The admin dashboard (React app) will be created next. It will allow you to:
- Upload posters and events
- Manage timetables
- Configure kiosks
- View analytics

### 3. **Set Up Kiosk App**

The kiosk application (Electron + React) will be the end-user interface.

### 4. **Implement AI Pipeline**

The RAG (Retrieval Augmented Generation) pipeline needs to be implemented in the backend to:
- Process queries using vector search
- Integrate with OpenAI API
- Implement caching strategies

---

## 🐛 Troubleshooting

### Backend won't start

**Error: "Could not connect to database"**
```powershell
# Check if PostgreSQL is running
# On Windows, check Services or run:
Get-Service postgresql*

# Test connection
psql -U postgres -h localhost -p 5432
```

**Error: "Redis connection failed"**
```powershell
# Check if Redis is running
redis-cli ping

# If not installed, install via Chocolatey:
choco install redis-64
```

### Import errors in Python

```powershell
# Make sure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### Port already in use

```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace <PID> with the process ID)
taskkill /PID <PID> /F
```

---

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Redis Documentation](https://redis.io/docs/)
- [OpenAI API Documentation](https://platform.openai.com/docs/)

---

## 🤝 Need Help?

If you encounter any issues:

1. Check the logs: `docker-compose logs backend` or look at the console output
2. Ensure all environment variables are set correctly
3. Verify that all required services (PostgreSQL, Redis) are running
4. Check that you're using the correct Python version (3.11+)

---

## ✅ Checklist

Before proceeding to development, ensure:

- [ ] PostgreSQL is running and database is created
- [ ] Redis is running and accessible
- [ ] Backend starts without errors
- [ ] Can access http://localhost:8000/docs
- [ ] Health check endpoint returns success
- [ ] Can make API calls to `/api/v1/ask/`
- [ ] Environment variables are properly configured
- [ ] OpenAI API key is valid (if testing AI features)

---

**You're now ready to start building the Virtual AI Receptionist! 🎉**

Next: Check out the [Development Guide](./DEVELOPMENT.md) for information on contributing and extending the system.
