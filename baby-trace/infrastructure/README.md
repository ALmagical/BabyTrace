# BabyTrace Infrastructure

This directory contains deployment and infrastructure configuration.

## Docker Setup

### Quick Start

```bash
cd docker
docker-compose up -d
```

### Services

- **PostgreSQL** (port 5432): Database
- **Backend** (port 8000): FastAPI application
- **pgAdmin** (port 5050): Database management UI

### Access

- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- pgAdmin: http://localhost:5050
  - Email: admin@example.com
  - Password: admin

### Commands

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f backend

# Restart a service
docker-compose restart backend

# Rebuild containers
docker-compose up -d --build
```

## Environment Variables

Copy `.env.example` to `.env` and configure:

```env
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/babytrace
SECRET_KEY=your-secret-key-change-in-production
```

## Production Deployment

For production deployment:

1. Update `SECRET_KEY` with a secure random value
2. Configure proper CORS origins
3. Set up SSL/TLS
4. Use environment-specific configurations
5. Set up backup strategies for database

## Database Backup

```bash
# Backup database
docker-compose exec postgres pg_dump -U postgres babytrace > backup.sql

# Restore database
docker-compose exec -T postgres psql -U postgres babytrace < backup.sql
```
