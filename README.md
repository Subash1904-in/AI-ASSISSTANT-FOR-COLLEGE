# Virtual AI Receptionist for College Campus

A production-ready kiosk-based campus information hub and virtual receptionist that provides:
- Natural language Q&A about faculty, courses, events, and facilities
- Indoor/outdoor campus navigation guidance
- Digital signage for posters, videos, and event information
- Easy-to-use admin dashboard for content management

## 🎯 Key Features

### For Students & Visitors
- **AI-Powered Q&A**: Ask questions via text or voice
- **Campus Navigation**: Get step-by-step directions to any location
- **Live Events**: View ongoing and upcoming campus events
- **Timetable Access**: Check class schedules and faculty availability

### For Administrators
- **Content Management**: Upload posters, videos, and announcements
- **Scheduling**: Set display times and target specific kiosks
- **Timetable Management**: Import/edit class schedules
- **Analytics**: Monitor kiosk usage and query patterns

## 🏗️ Architecture

### Tech Stack
- **Backend**: FastAPI (Python 3.11+)
- **Frontend (Admin)**: React + TypeScript + Vite
- **Frontend (Kiosk)**: Electron + React
- **Databases**: 
  - PostgreSQL (structured data)
  - Firestore/MongoDB (events, metadata)
  - Redis (caching)
  - ChromaDB/FAISS (vector search)
- **Storage**: AWS S3 / Firebase Storage
- **AI**: OpenAI API + Local LLM fallback
- **Deployment**: Docker + Kubernetes/ECS

### Core Components
1. **Admin Dashboard** - Content and kiosk management
2. **Backend API** - FastAPI server handling all business logic
3. **AI Engine** - RAG pipeline with OpenAI integration
4. **Kiosk App** - Full-screen interactive interface
5. **Navigation Module** - Graph-based pathfinding
6. **Web Scraper** - Automated content ingestion
7. **Monitoring** - Prometheus + Grafana + Sentry

## 📋 Project Structure

```
virtual-ai-receptionist/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Config, security, dependencies
│   │   ├── models/         # Database models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   └── ai/             # RAG pipeline, embeddings
│   ├── alembic/            # Database migrations
│   ├── tests/
│   └── requirements.txt
│
├── admin-dashboard/        # React admin interface
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── utils/
│   ├── public/
│   └── package.json
│
├── kiosk-app/             # Electron kiosk application
│   ├── src/
│   │   ├── main/          # Electron main process
│   │   ├── renderer/      # React UI
│   │   └── shared/
│   └── package.json
│
├── scraper/               # Web scraping service
│   ├── spiders/
│   ├── pipelines/
│   └── scrapy.cfg
│
├── navigation/            # Navigation module
│   ├── graph/             # Graph-based pathfinding
│   └── slam/              # Future SLAM integration
│
├── database/              # Database schemas and migrations
│   ├── postgres/
│   └── firestore/
│
├── deployment/            # Deployment configurations
│   ├── docker/
│   ├── kubernetes/
│   ├── terraform/
│   └── nginx/
│
├── docs/                  # Documentation
│   ├── api/
│   ├── deployment/
│   └── user-guides/
│
└── docker-compose.yml
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose

### Local Development Setup

1. **Clone and setup environment**
```bash
git clone <repository-url>
cd virtual-ai-receptionist
cp .env.example .env
# Edit .env with your configuration
```

2. **Start infrastructure services**
```bash
docker-compose up -d postgres redis
```

3. **Backend setup**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

4. **Admin Dashboard setup**
```bash
cd admin-dashboard
npm install
npm run dev
```

5. **Kiosk App setup**
```bash
cd kiosk-app
npm install
npm run dev
```

## 📊 Performance Targets

- **Latency**: 95% of queries < 2s (cached), < 5s (uncached)
- **Availability**: 99% uptime
- **Response Time**: < 2s median for common queries
- **Scalability**: Support dozens of kiosks

## 🔒 Security

- OAuth2/SSO for admin authentication
- HTTPS/TLS for all communications
- Encrypted data at rest and in transit
- API key authentication for kiosks
- Rate limiting and DDoS protection
- Regular security audits

## 📈 Roadmap

### Phase 0 - Prototype (Current)
- [x] System design and architecture
- [ ] Basic backend + simple kiosk UI
- [ ] OpenAI integration with basic RAG
- [ ] Static map navigation

### Phase 1 - MVP
- [ ] Full React/Electron kiosk
- [ ] Admin dashboard
- [ ] Firestore + S3 storage
- [ ] Redis caching
- [ ] Vector DB with RAG

### Phase 2 - Production
- [ ] SLAM navigation option
- [ ] Monitoring and logging
- [ ] CI/CD pipeline
- [ ] Multi-kiosk deployment
- [ ] SSO authentication

### Phase 3 - Enhancements
- [ ] Local LLM fallback
- [ ] Analytics dashboard
- [ ] Multilingual support
- [ ] Mobile admin app

## 📝 API Documentation

API docs available at: `http://localhost:8000/docs` (when backend is running)

Key endpoints:
- `POST /api/v1/ask` - Submit queries
- `GET /api/v1/navigate` - Get navigation routes
- `GET /api/v1/kiosk/config` - Fetch kiosk configuration
- `POST /api/v1/upload` - Upload media content
- `GET /api/v1/timetable` - Retrieve timetables

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd admin-dashboard
npm test

cd kiosk-app
npm test
```

## 📦 Deployment

See [deployment documentation](./docs/deployment/) for detailed instructions.

```bash
# Build all containers
docker-compose build

# Deploy to production
./deployment/scripts/deploy.sh production
```

## 🛠️ Hardware Requirements

### Per Kiosk
- Raspberry Pi 5 (8GB) or Intel NUC
- SSD storage (minimum 128GB)
- USB camera (1080p)
- Noise-cancelling microphone
- Speakers
- Touchscreen display (15-24")
- Optional: LiDAR sensor for SLAM

### Cloud Infrastructure
- Backend: 2-4 vCPU, 4-8GB RAM
- Database: PostgreSQL RDS (small instance)
- Redis: 1-2GB
- Storage: S3 bucket with CloudFront CDN

## 📄 License

[Add your license here]

## 👥 Contributors

[Add contributors here]

## 📞 Support

For issues and questions, please open an issue on GitHub or contact [your-email@college.edu]

---

**Built with ❤️ for our college community**
