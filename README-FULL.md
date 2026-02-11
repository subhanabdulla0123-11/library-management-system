# Library Management System

Full-stack application with FastAPI backend and Streamlit frontend for online library management.

## Features

### Backend (FastAPI)
- JWT Authentication
- Role-based access (Admin, Member)
- Book management with search
- Category management
- Borrowing system with availability check
- Automatic fine calculation for late returns
- Pagination support

### Frontend (Streamlit)
- Clean, intuitive web interface
- Login/Register functionality
- Role-based dashboards:
  - **Admin**: Add/manage books, create categories, view all borrows
  - **Member**: Browse books, borrow/return books, view borrowing history and fines
- Real-time search and filtering
- Book availability tracking

## Quick Start

```bash
cd library-management-system
docker-compose up
```

**Access Points:**
- Frontend UI: http://localhost:8502
- Backend API: http://localhost:8001
- API Docs: http://localhost:8001/docs

## Technology Stack

**Backend:** Python 3.11+, FastAPI, MySQL 8.0, SQLAlchemy, Alembic, JWT, Bcrypt
**Frontend:** Streamlit, Requests
**DevOps:** Docker, Docker Compose
