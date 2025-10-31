# System Architecture Diagram

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        PRESENTATION LAYER                            │
├──────────────────────┬──────────────────────┬──────────────────────┤
│   Admin Dashboard    │    Kiosk App         │   Mobile App         │
│   (React + Vite)     │  (Electron+React)    │  (Future)            │
│   - Upload media     │  - Idle carousel     │  - Quick posting     │
│   - Manage content   │  - Voice/text query  │  - Notifications     │
│   - Analytics        │  - Navigation        │  - Alerts            │
└──────────────────────┴──────────────────────┴──────────────────────┘
                               ↓ HTTPS ↓
┌─────────────────────────────────────────────────────────────────────┐
│                      APPLICATION LAYER                               │
├─────────────────────────────────────────────────────────────────────┤
│                    FastAPI Backend (Python)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │ Auth Service │  │  AI Engine   │  │  Navigation  │              │
│  │ - JWT tokens │  │  - RAG       │  │  - Pathfind  │              │
│  │ - RBAC       │  │  - OpenAI    │  │  - Maps      │              │
│  └──────────────┘  └──────────────┘  └──────────────┘              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐              │
│  │Media Service │  │Query Service │  │Kiosk Service │              │
│  │ - S3 upload  │  │ - Caching    │  │ - Config     │              │
│  │ - CDN urls   │  │ - Processing │  │ - Heartbeat  │              │
│  └──────────────┘  └──────────────┘  └──────────────┘              │
└─────────────────────────────────────────────────────────────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│                       DATA LAYER                                     │
├────────────┬──────────────┬────────────┬────────────┬──────────────┤
│ PostgreSQL │   Redis      │ ChromaDB   │  Firestore │    AWS S3    │
│ (Primary)  │  (Cache)     │ (Vectors)  │ (Optional) │  (Storage)   │
│            │              │            │            │              │
│ - Users    │ - Queries    │ - Embedds  │ - Events   │ - Images     │
│ - Faculty  │ - Sessions   │ - Docs     │ - Posters  │ - Videos     │
│ - Depts    │ - Rate Limit │ - Search   │ - Metadata │ - PDFs       │
│ - Events   │              │            │            │              │
│ - Kiosks   │              │            │            │              │
└────────────┴──────────────┴────────────┴────────────┴──────────────┘
                               ↓
┌─────────────────────────────────────────────────────────────────────┐
│                    EXTERNAL SERVICES                                 │
├─────────────────────────────────────────────────────────────────────┤
│  OpenAI API  │  Google SSO  │  Cloud STT/TTS  │  Email/SMS         │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Request Flow - AI Query

```
User Query (Kiosk)
       ↓
┌──────────────┐
│ "Where is    │
│  the lab?"   │
└──────────────┘
       ↓
┌──────────────────────────────────────┐
│  1. Kiosk App                         │
│     - Capture text/voice              │
│     - Send to backend API             │
└──────────────────────────────────────┘
       ↓ POST /api/v1/ask/
┌──────────────────────────────────────┐
│  2. API Gateway                       │
│     - Rate limiting check             │
│     - Request logging                 │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  3. Cache Check (Redis)               │
│     - Hash query                      │
│     - Check if cached                 │
│     ├─ HIT → Return cached answer     │
│     └─ MISS → Continue                │
└──────────────────────────────────────┘
       ↓ Cache Miss
┌──────────────────────────────────────┐
│  4. Query Classification              │
│     - Detect intent (navigation,      │
│       faculty, timetable, etc.)       │
│     - Extract entities                │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  5. Structured DB Check               │
│     - Check if direct answer exists   │
│       (e.g., faculty email in DB)     │
│     └─ If found → Format & return     │
└──────────────────────────────────────┘
       ↓ Not in DB
┌──────────────────────────────────────┐
│  6. Vector Search (RAG)               │
│     - Embed query                     │
│     - Search ChromaDB                 │
│     - Retrieve top K documents        │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  7. Prompt Construction               │
│     - System instructions             │
│     - Retrieved context               │
│     - User query                      │
│     - Guardrails                      │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  8. LLM Call                          │
│     - Primary: OpenAI GPT-4           │
│     - Fallback: Local Llama3          │
│     - Offline: Cached responses       │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  9. Post-Processing                   │
│     - Format answer                   │
│     - Add sources                     │
│     - Generate suggestions            │
│     - Add navigation links            │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  10. Cache Result (Redis)             │
│      - Store for future queries       │
│      - TTL: 1 hour                    │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  11. Return to User                   │
│      - JSON response                  │
│      - Answer + metadata              │
└──────────────────────────────────────┘
       ↓
Display on Kiosk
```

---

## Data Flow - Admin Uploads Content

```
Admin (Dashboard)
       ↓
┌──────────────────────────────────────┐
│  1. Upload Poster/Event               │
│     - Drag & drop file                │
│     - Fill metadata form              │
│     - Set schedule                    │
└──────────────────────────────────────┘
       ↓ POST /api/v1/upload
┌──────────────────────────────────────┐
│  2. Authentication Check              │
│     - Verify JWT token                │
│     - Check role (admin/editor)       │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  3. File Validation                   │
│     - Check file type                 │
│     - Check file size                 │
│     - Validate metadata               │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  4. Upload to S3                      │
│     - Generate unique filename        │
│     - Upload to bucket                │
│     - Get URL                         │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  5. Create Database Record            │
│     - PostgreSQL: Core metadata       │
│     - Firestore: Real-time sync data  │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  6. Generate CloudFront URL           │
│     - Signed URL for security         │
│     - CDN for fast delivery           │
└──────────────────────────────────────┘
       ↓
┌──────────────────────────────────────┐
│  7. Notify Kiosks (via Redis Pub/Sub) │
│     - Publish update event            │
│     - Kiosks subscribe and sync       │
└──────────────────────────────────────┘
       ↓
Kiosks Display New Content
```

---

## Kiosk Operation Flow

```
┌──────────────────────────────────────┐
│  IDLE MODE (Default State)            │
│  - Display poster carousel            │
│  - Show upcoming events               │
│  - Current time/weather               │
│  - Person detection active            │
└──────────────────────────────────────┘
       ↓ Person detected
┌──────────────────────────────────────┐
│  WAKE UP                              │
│  - Show welcome screen                │
│  - Activate microphone                │
│  - Show quick actions                 │
└──────────────────────────────────────┘
       ↓ User interaction
┌──────────────────────────────────────┐
│  INTERACTIVE MODE                     │
│  ┌────────────┬──────────────┐        │
│  │ Text Input │ Voice Input  │        │
│  │ or         │ or           │        │
│  │ Quick      │ Navigation   │        │
│  │ Actions    │ Request      │        │
│  └────────────┴──────────────┘        │
└──────────────────────────────────────┘
       ↓ Query
┌──────────────────────────────────────┐
│  PROCESSING                           │
│  - Send to backend                    │
│  - Show loading animation             │
│  - Handle voice feedback              │
└──────────────────────────────────────┘
       ↓ Response
┌──────────────────────────────────────┐
│  DISPLAY RESULT                       │
│  - Show answer                        │
│  - Display navigation map (if needed) │
│  - Provide follow-up suggestions      │
│  - Text-to-speech (optional)          │
└──────────────────────────────────────┘
       ↓ Timeout (30s)
Return to IDLE MODE
```

---

## Database Schema Relationships

```
┌─────────────┐
│ departments │
│─────────────│
│ id          │◄────┐
│ name        │     │
│ code        │     │
│ building    │     │
└─────────────┘     │
                    │
                    │ dept_id
    ┌───────────────┴────────────────┐
    │                                │
┌───┴─────┐                   ┌──────┴────┐
│ faculty │                   │ timetable │
│─────────│                   │───────────│
│ id      │◄────┐             │ id        │
│ name    │     │             │ day       │
│ dept_id │     │             │ start     │
│ email   │     │             │ end       │
└─────────┘     │             │ subject   │
                │             │ dept_id   │
                │ faculty_id  │ faculty_id│
                └─────────────┤ room      │
                              └───────────┘

┌────────┐
│ events │
│────────│
│ id     │
│ title  │
│ start  │
│ end    │
│ venue  │
│ poster │
└────────┘

┌────────┐
│ kiosks │
│────────│
│ id     │
│ loc    │
│ api_key│
│ status │
└────────┘

┌───────┐
│ users │
│───────│
│ id    │
│ email │
│ role  │
│ pass  │
└───────┘
```

---

## Deployment Architecture (Production)

```
                     ┌──────────────┐
                     │   Route 53   │
                     │     DNS      │
                     └──────┬───────┘
                            ↓
                     ┌──────────────┐
                     │ CloudFront   │
                     │     CDN      │
                     └──────┬───────┘
                            ↓
        ┌───────────────────┴───────────────────┐
        ↓                                       ↓
┌───────────────┐                       ┌───────────────┐
│ S3 Bucket     │                       │ Load Balancer │
│ (Static)      │                       │ (ALB/ELB)     │
└───────────────┘                       └───────┬───────┘
                                                ↓
                                        ┌───────────────┐
                                        │ ECS/K8s       │
                                        │ (Backend)     │
                                        └───────┬───────┘
                    ┌───────────────────────────┼───────────────────┐
                    ↓                           ↓                   ↓
            ┌───────────────┐          ┌───────────────┐   ┌───────────────┐
            │   RDS         │          │ ElastiCache   │   │  VectorDB     │
            │ (PostgreSQL)  │          │   (Redis)     │   │  (Managed)    │
            └───────────────┘          └───────────────┘   └───────────────┘

                                Monitoring & Logging
                    ┌───────────────────────────────────────┐
                    │  CloudWatch  │  Sentry  │  Prometheus │
                    └───────────────────────────────────────┘
```

---

## Security Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Security Layers                          │
├─────────────────────────────────────────────────────────────────┤
│  Layer 1: Network Security                                       │
│  - HTTPS/TLS everywhere                                          │
│  - VPC isolation                                                 │
│  - Security groups                                               │
│  - WAF (Web Application Firewall)                                │
├─────────────────────────────────────────────────────────────────┤
│  Layer 2: Application Security                                   │
│  - JWT authentication                                            │
│  - Role-based access control (RBAC)                              │
│  - API rate limiting                                             │
│  - Input validation (Pydantic)                                   │
│  - SQL injection prevention (ORM)                                │
├─────────────────────────────────────────────────────────────────┤
│  Layer 3: Data Security                                          │
│  - Encryption at rest (database)                                 │
│  - Encryption in transit (TLS)                                   │
│  - Secrets management (AWS Secrets Manager)                      │
│  - Password hashing (bcrypt)                                     │
├─────────────────────────────────────────────────────────────────┤
│  Layer 4: Monitoring & Audit                                     │
│  - Request logging                                               │
│  - Audit trails                                                  │
│  - Error tracking (Sentry)                                       │
│  - Intrusion detection                                           │
└─────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    FRONTEND TECHNOLOGIES                         │
├──────────────────────┬──────────────────────┬───────────────────┤
│  Admin Dashboard     │    Kiosk App         │   Future Mobile   │
│  - React 18          │  - Electron 28       │  - React Native   │
│  - TypeScript 5      │  - React 18          │  - Expo           │
│  - Vite              │  - TypeScript 5      │                   │
│  - TailwindCSS       │  - Web Speech API    │                   │
│  - React Query       │  - OpenCV.js         │                   │
│  - Zustand           │  - LocalStorage      │                   │
└──────────────────────┴──────────────────────┴───────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    BACKEND TECHNOLOGIES                          │
├─────────────────────────────────────────────────────────────────┤
│  Core Framework                                                  │
│  - FastAPI 0.109     - Async/await native                        │
│  - Python 3.11+      - Type hints throughout                     │
│  - Uvicorn           - ASGI server                               │
│  - Pydantic v2       - Data validation                           │
├─────────────────────────────────────────────────────────────────┤
│  AI & ML                                                         │
│  - OpenAI API        - GPT-4 for NLU/NLG                         │
│  - LangChain         - RAG orchestration                         │
│  - ChromaDB          - Vector database                           │
│  - Sentence-Trans.   - Embeddings                                │
├─────────────────────────────────────────────────────────────────┤
│  Data Layer                                                      │
│  - SQLAlchemy 2.0    - Async ORM                                 │
│  - Alembic           - Migrations                                │
│  - PostgreSQL 15     - Primary database                          │
│  - Redis 7           - Cache & sessions                          │
│  - Firestore         - Real-time sync (optional)                 │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│                    DEVOPS & INFRASTRUCTURE                       │
├─────────────────────────────────────────────────────────────────┤
│  - Docker            - Containerization                          │
│  - Docker Compose    - Local development                         │
│  - Kubernetes        - Production orchestration                  │
│  - GitHub Actions    - CI/CD                                     │
│  - Terraform         - Infrastructure as Code                    │
│  - AWS/GCP           - Cloud platform                            │
└─────────────────────────────────────────────────────────────────┘
```

---

This architecture supports:
- ✅ Scalability (horizontal scaling)
- ✅ High availability (99%+ uptime)
- ✅ Fast response times (< 2s)
- ✅ Offline capabilities
- ✅ Security best practices
- ✅ Monitoring and observability
