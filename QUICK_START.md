# Quick Start Guide - Run the System in 5 Minutes ⚡

This guide will get your Virtual AI Receptionist backend running in under 5 minutes.

## Prerequisites Check ✅

Make sure you have these installed:
- Docker Desktop (Running)
- OR Python 3.11+ (if not using Docker)

---

## Option 1: Using Docker (Recommended) 🐳

### Step 1: Navigate to Project
```powershell
cd "C:\Users\ssuba\AI Assisstant for college\virtual-ai-receptionist"
```

### Step 2: Create Environment File
```powershell
# Copy the example file
Copy-Item .env.example .env

# Edit .env - You MUST set these:
# 1. SECRET_KEY (generate with: python -c "import secrets; print(secrets.token_hex(32))")
# 2. JWT_SECRET_KEY (different from SECRET_KEY)
# 3. OPENAI_API_KEY (your OpenAI key)
# 4. POSTGRES_PASSWORD (any secure password)

notepad .env
```

**Minimum Required in .env:**
```env
SECRET_KEY=your-generated-secret-key-here
JWT_SECRET_KEY=your-generated-jwt-secret-here
POSTGRES_PASSWORD=your-secure-password
OPENAI_API_KEY=sk-your-openai-key-here
```

### Step 3: Start the System
```powershell
# Start PostgreSQL and Redis
docker-compose up -d postgres redis

# Wait 10 seconds for databases to initialize
Start-Sleep -Seconds 10

# Start the backend
docker-compose up backend
```

### Step 4: Access the System 🎉
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **API Base**: http://localhost:8000/api/v1

---

## Option 2: Manual Setup (Without Docker) 💻

### Step 1: Install PostgreSQL and Redis

**PostgreSQL:**
```powershell
# Download from: https://www.postgresql.org/download/windows/
# Or using Chocolatey:
choco install postgresql

# Create database
psql -U postgres
CREATE DATABASE college_receptionist;
\q
```

**Redis:**
```powershell
# Using Chocolatey:
choco install redis-64

# Or download from: https://github.com/microsoftarchive/redis/releases
```

### Step 2: Set Up Python Backend
```powershell
cd backend

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure Environment
```powershell
# Copy environment file
cd ..
Copy-Item .env.example .env

# Edit it (same as Docker option above)
notepad .env
```

### Step 4: Run the Backend
```powershell
cd backend

# Make sure venv is activated
.\venv\Scripts\Activate.ps1

# Run the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Step 5: Access the System 🎉
Same as Docker option above!

---

## First API Calls 🚀

### Test Health Check
```powershell
# Using PowerShell
Invoke-RestMethod -Uri http://localhost:8000/health
```

### Ask a Question
```powershell
$headers = @{
    "Content-Type" = "application/json"
}

$body = @{
    query = "Where is the library?"
    locale = "en_IN"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8000/api/v1/ask/ -Method POST -Headers $headers -Body $body
```

### Create First User
```powershell
$body = @{
    email = "admin@college.edu"
    password = "SecurePass123!"
    full_name = "Admin User"
    role = "admin"
} | ConvertTo-Json

Invoke-RestMethod -Uri http://localhost:8000/api/v1/auth/register -Method POST -Headers $headers -Body $body
```

### Login
```powershell
$loginBody = "username=admin@college.edu&password=SecurePass123!"
$response = Invoke-RestMethod -Uri http://localhost:8000/api/v1/auth/login -Method POST -Body $loginBody -ContentType "application/x-www-form-urlencoded"

# Save the token
$token = $response.access_token
Write-Host "Token: $token"
```

### Make Authenticated Request
```powershell
$authHeaders = @{
    "Authorization" = "Bearer $token"
}

Invoke-RestMethod -Uri http://localhost:8000/api/v1/auth/me -Headers $authHeaders
```

---

## Using the Interactive API Docs (Easiest!) 🌐

1. Open your browser to: http://localhost:8000/docs

2. You'll see all available endpoints

3. Click on any endpoint (e.g., `POST /api/v1/ask/`)

4. Click "Try it out"

5. Fill in the request body:
```json
{
  "query": "Where is the AI lab?",
  "locale": "en_IN"
}
```

6. Click "Execute"

7. See the response!

---

## Troubleshooting 🔧

### "Port 8000 already in use"
```powershell
# Find what's using the port
netstat -ano | findstr :8000

# Kill the process (replace <PID>)
taskkill /PID <PID> /F
```

### "Could not connect to PostgreSQL"
```powershell
# Check if PostgreSQL is running
Get-Service postgresql*

# Start it if not running
Start-Service postgresql-x64-15  # (adjust name)
```

### "Redis connection failed"
```powershell
# Check Redis
redis-cli ping

# Should return "PONG"
```

### "Module not found" errors
```powershell
# Make sure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### Docker issues
```powershell
# Check Docker is running
docker ps

# View logs
docker-compose logs backend

# Restart everything
docker-compose down
docker-compose up -d
```

---

## What You Can Do Now 🎯

### 1. Explore the API
- Visit http://localhost:8000/docs
- Try all the endpoints
- See request/response schemas

### 2. Test Query Processing
- Ask questions via `/api/v1/ask/`
- Check if caching works (ask same question twice)

### 3. Test Authentication
- Register users
- Login and get JWT tokens
- Make authenticated requests

### 4. Check Kiosk Endpoints
- Get kiosk configuration
- Send heartbeat signals

---

## Next Steps After Quick Start ⏭️

Now that your system is running:

1. **Read IMPLEMENTATION_SUMMARY.md** - See what's been built
2. **Review ROADMAP.md** - Understand the implementation plan
3. **Check GETTING_STARTED.md** - Detailed setup guide
4. **Start Building Features** - Follow Phase 1 in ROADMAP.md

---

## Important Files & Locations 📂

```
virtual-ai-receptionist/
├── .env                    # Your environment config (edit this!)
├── docker-compose.yml      # Docker services
├── backend/app/main.py     # Backend entry point
├── backend/app/api/        # API endpoints
├── backend/app/models/     # Database models
└── backend/requirements.txt # Python dependencies
```

---

## Stopping the System 🛑

### Docker
```powershell
# Stop but keep data
docker-compose stop

# Stop and remove containers (keeps data)
docker-compose down

# Stop and remove everything including data
docker-compose down -v
```

### Manual
```powershell
# Press Ctrl+C in the terminal running uvicorn
```

---

## Default Ports 🔌

- Backend API: **8000**
- PostgreSQL: **5432**
- Redis: **6379**
- ChromaDB: **8001**
- Prometheus: **9090** (monitoring profile)
- Grafana: **3001** (monitoring profile)

---

## Need Help? 🆘

1. Check the logs:
   - Docker: `docker-compose logs backend`
   - Manual: Look at terminal output

2. Verify environment variables in `.env`

3. Make sure all services are running:
   - Docker: `docker-compose ps`
   - Manual: Check PostgreSQL and Redis

4. Check the documentation:
   - GETTING_STARTED.md - Detailed setup
   - IMPLEMENTATION_SUMMARY.md - What's implemented
   - ROADMAP.md - Implementation plan

---

## Success Checklist ✅

- [ ] Backend starts without errors
- [ ] Can access http://localhost:8000/docs
- [ ] Health check returns "healthy"
- [ ] Can register a user
- [ ] Can login and get token
- [ ] Can ask a question via `/api/v1/ask/`

**If all checked, you're ready to start building! 🎉**

---

**Happy Coding! 🚀**
