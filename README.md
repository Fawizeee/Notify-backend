# WebNotify Backend

FastAPI backend for a school notification system with push notification support.

## Features

- School registration with admin account creation
- PostgreSQL database with SQLAlchemy ORM
- Password hashing and validation
- Comprehensive error handling
- Clean architecture (Routes → Services → Repository)

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the root directory:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/webnotify_db
PROJECT_NAME=WebNotify Backend
API_V1_STR=/api/v1
DEBUG=False
DB_POOL_SIZE=5
DB_MAX_OVERFLOW=10
DB_POOL_TIMEOUT=30
DB_POOL_RECYCLE=3600
```

### 3. Run Database Migrations

```bash
alembic upgrade head
```

### 4. Run the Application

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

API documentation:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## API Endpoints

### POST /api/v1/auth/school/signup

Register a new school with admin account.

**Request Body:**
```json
{
  "school_name": "Springfield Elementary School",
  "school_type": "Primary",
  "address": "123 Education Street",
  "city": "Springfield",
  "state": "Illinois",
  "admin_name": "John Doe",
  "admin_role": "Principal",
  "admin_email": "john.doe@springfield.edu",
  "admin_phone": "+1234567890",
  "password": "SecurePass123",
  "estimated_student_count": 500
}
```

**Response (201 Created):**
```json
{
  "school_id": 1,
  "admin_id": 1,
  "school_name": "Springfield Elementary School",
  "admin_email": "john.doe@springfield.edu",
  "message": "School registered successfully"
}
```

**Error Responses:**
- `400 Bad Request`: Validation errors (missing fields, invalid format, weak password)
- `409 Conflict`: Duplicate school name or admin email
- `500 Internal Server Error`: Database/application errors

## Validation Rules

- **school_name**: Required, unique, non-empty string (max 255 chars)
- **school_type**: Required, one of: "Primary", "Secondary", "College", "University"
- **address**: Required, non-empty string (max 500 chars)
- **city**: Required, non-empty string (max 100 chars)
- **state**: Required, non-empty string (max 100 chars)
- **admin_name**: Required, non-empty string (max 255 chars)
- **admin_role**: Required, one of: "Principal", "ICT Officer", "Admin Staff"
- **admin_email**: Required, valid email format, unique
- **admin_phone**: Optional string (max 20 chars)
- **password**: Required, minimum 8 characters, must contain at least one letter and one number
- **estimated_student_count**: Required, positive integer

## Database Schema

### schools
- `id` (Primary Key)
- `school_name` (Unique)
- `school_type` (Enum: Primary, Secondary, College, University)
- `address`
- `city`
- `state`
- `estimated_student_count`
- `created_at`
- `updated_at`

### school_admins
- `id` (Primary Key)
- `school_id` (Foreign Key → schools.id, Unique)
- `admin_name`
- `admin_role`
- `admin_email` (Unique)
- `admin_phone` (Nullable)
- `password_hash`
- `created_at`
- `updated_at`

## Project Structure

```
Notify-backend/
├── app/
│   ├── api/v1/routes/     # API endpoints
│   ├── core/              # Configuration and security
│   ├── db/                # Database setup
│   ├── models/            # SQLAlchemy models
│   ├── schemas/           # Pydantic schemas
│   ├── repositories/      # Database operations
│   ├── services/          # Business logic
│   └── exceptions/        # Exception handlers
├── alembic/               # Database migrations
└── requirements.txt       # Python dependencies
```

