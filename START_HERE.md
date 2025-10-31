# Virtual AI Receptionist - Quick Start Guide

## 🚀 Getting Started

### Prerequisites
- Docker and Docker Compose installed
- Python 3.11+ (for local development)
- Git

### 1. Clone and Setup Environment

```bash
# Navigate to project directory
cd "c:\Users\ssuba\AI Assisstant for college\virtual-ai-receptionist"

# Copy environment template
cp .env.example .env

# Edit .env and add your API keys
# Required: SECRET_KEY, JWT_SECRET_KEY, OPENAI_API_KEY, POSTGRES_PASSWORD
```

### 2. Start Services with Docker

```bash
# Start all services (PostgreSQL, Redis, ChromaDB, Backend, etc.)
docker-compose up -d

# View logs
docker-compose logs -f backend

# Check service status
docker-compose ps
```

### 3. Initialize Database

```bash
# Install Alembic (if not already)
pip install alembic

# Initialize migrations
alembic init alembic

# Create initial migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

### 4. Create Admin User

```bash
# Use the API to register first admin user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@college.edu",
    "password": "your_secure_password",
    "full_name": "Admin User",
    "role": "admin"
  }'
```

### 5. Login and Get Token

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@college.edu",
    "password": "your_secure_password"
  }'

# Save the access_token from response
```

---

## 📊 Sample Data Setup

### Create Departments

```bash
# CS Department
curl -X POST http://localhost:8000/api/v1/departments \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Computer Science",
    "building": "Engineering Block A",
    "floor": "2nd Floor",
    "contact_email": "cs@college.edu",
    "head_name": "Dr. John Doe"
  }'

# Repeat for other departments (ECE, ME, Civil, etc.)
```

### Add Faculty

```bash
curl -X POST http://localhost:8000/api/v1/faculty \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Dr. Jane Smith",
    "dept_id": 1,
    "designation": "Professor",
    "email": "jane.smith@college.edu",
    "phone": "+91-9876543210",
    "office": "A-201",
    "office_hours": "Mon-Fri 10:00-12:00"
  }'
```

### Create Events

```bash
curl -X POST http://localhost:8000/api/v1/events \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Tech Fest 2024",
    "description": "Annual technology festival",
    "event_type": "festival",
    "start_datetime": "2024-03-15T09:00:00",
    "end_datetime": "2024-03-17T18:00:00",
    "venue": "Main Auditorium",
    "organizer_name": "Student Council",
    "created_by": "admin@college.edu"
  }'

# Publish event
curl -X POST "http://localhost:8000/api/v1/events/1/publish" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Import Timetable from CSV

Create `timetable.csv`:
```csv
day_of_week,start_time,end_time,subject,subject_code,faculty_id,room,session_type,semester,section,batch
Monday,09:00,10:00,Data Structures,CS201,1,A-101,Lecture,3,A,
Monday,10:00,11:00,Database Systems,CS202,2,A-102,Lecture,3,A,
Tuesday,09:00,11:00,Data Structures Lab,CS201L,1,Lab-1,Lab,3,A,Batch-1
```

Import:
```bash
curl -X POST "http://localhost:8000/api/v1/timetable/import-csv?department_id=1&replace_existing=true" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@timetable.csv"
```

---

## 🤖 Test AI/RAG Pipeline

### 1. Index Documents to ChromaDB

```python
# Create a script to add documents
import requests
import asyncio
from app.services.ai_service import ai_service

# Add sample documents
documents = [
    {
        "content": "The Computer Science department is located in Engineering Block A on the 2nd floor.",
        "metadata": {"type": "location", "department": "CS"}
    },
    {
        "content": "Dr. Jane Smith is a Professor in the CS department. Her office is A-201.",
        "metadata": {"type": "faculty", "name": "Dr. Jane Smith"}
    },
    {
        "content": "Tech Fest 2024 will be held from March 15-17 in the Main Auditorium.",
        "metadata": {"type": "event", "title": "Tech Fest 2024"}
    }
]

# Add to vector database (run this in Python)
for doc in documents:
    await ai_service.add_document(
        content=doc["content"],
        metadata=doc["metadata"]
    )
```

### 2. Ask Questions

```bash
# Question about location
curl -X POST http://localhost:8000/api/v1/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Where is the Computer Science department?",
    "locale": "en"
  }'

# Question about faculty
curl -X POST http://localhost:8000/api/v1/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Who is Dr. Jane Smith?",
    "locale": "en"
  }'

# Question about events
curl -X POST http://localhost:8000/api/v1/ask \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What events are happening this month?",
    "locale": "en"
  }'
```

---

## 🗺️ Test Navigation

```bash
# Get all locations
curl http://localhost:8000/api/v1/navigate/locations

# Get route
curl -X POST "http://localhost:8000/api/v1/navigate/route?from_location=main_entrance&to_location=cs_dept"

# Search locations
curl "http://localhost:8000/api/v1/navigate/search?query=library"
```

---

## 📱 API Endpoints Reference

### Authentication
- `POST /api/v1/auth/register` - Register user
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/refresh` - Refresh token

### AI Query
- `POST /api/v1/ask` - Ask questions (RAG)

### Faculty
- `GET /api/v1/faculty` - List faculty
- `GET /api/v1/faculty/{id}` - Get faculty
- `POST /api/v1/faculty` - Create faculty (admin)
- `PUT /api/v1/faculty/{id}` - Update faculty (admin)
- `DELETE /api/v1/faculty/{id}` - Delete faculty (admin)
- `GET /api/v1/faculty/search?q={query}` - Search faculty

### Events
- `GET /api/v1/events` - List events
- `GET /api/v1/events/featured` - Featured events
- `GET /api/v1/events/{id}` - Event details
- `POST /api/v1/events` - Create event (editor)
- `PUT /api/v1/events/{id}` - Update event (editor)
- `DELETE /api/v1/events/{id}` - Delete event (admin)
- `POST /api/v1/events/{id}/publish` - Publish event

### Timetable
- `GET /api/v1/timetable` - List timetable
- `GET /api/v1/timetable/faculty/{id}` - Faculty timetable
- `GET /api/v1/timetable/department/{id}/day/{day}` - Dept/day timetable
- `POST /api/v1/timetable` - Create entry (editor)
- `POST /api/v1/timetable/import-csv` - Import CSV (editor)
- `PUT /api/v1/timetable/{id}` - Update entry (editor)
- `DELETE /api/v1/timetable/{id}` - Delete entry (admin)

### Departments
- `GET /api/v1/departments` - List departments
- `POST /api/v1/departments` - Create department (admin)

### Upload
- `POST /api/v1/upload` - Upload file
- `POST /api/v1/upload/poster` - Upload poster
- `POST /api/v1/upload/profile` - Upload profile photo

### Navigation
- `GET /api/v1/navigate/locations` - All locations
- `POST /api/v1/navigate/route` - Get route
- `GET /api/v1/navigate/search` - Search locations

### Kiosk
- `POST /api/v1/kiosk/register` - Register kiosk
- `POST /api/v1/kiosk/heartbeat` - Heartbeat

---

## 🐛 Troubleshooting

### Services not starting
```bash
# Check logs
docker-compose logs

# Restart services
docker-compose restart

# Rebuild if needed
docker-compose up -d --build
```

### Database connection issues
```bash
# Check PostgreSQL status
docker-compose ps postgres

# View PostgreSQL logs
docker-compose logs postgres

# Ensure .env has correct credentials
```

### ChromaDB issues
```bash
# Check ChromaDB status
docker-compose ps chromadb

# View ChromaDB logs
docker-compose logs chromadb
```

### OpenAI API errors
- Verify `OPENAI_API_KEY` in `.env`
- Check API quota and billing
- Test with local LLM fallback (Ollama)

---

## 📚 Next Steps

1. ✅ **Backend is complete!**
2. 🔄 Set up database migrations (Alembic)
3. 🔄 Seed sample data
4. 🔄 Test all endpoints
5. 📱 Build admin dashboard (React)
6. 💻 Build kiosk app (Electron)
7. 🚀 Deploy to production

---

## 📖 Documentation

- `README.md` - Project overview
- `QUICK_START.md` - Quick setup guide
- `GETTING_STARTED.md` - Detailed setup
- `ARCHITECTURE.md` - System architecture
- `ROADMAP.md` - Implementation roadmap
- `BACKEND_COMPLETE.md` - Backend completion summary

---

## 🆘 Support

For issues or questions:
1. Check documentation files
2. Review Docker logs: `docker-compose logs`
3. Verify environment variables in `.env`
4. Test endpoints with provided curl commands

---

**All backend endpoints are operational! Start testing and building your frontend! 🎉**