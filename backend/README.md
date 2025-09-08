# FastAPI Backend

A FastAPI-based backend service with MongoDB integration, providing RESTful API endpoints for the frontend application.

## Features

- **FastAPI Framework**: Modern, fast web framework for building APIs with Python
- **MongoDB Integration**: Async MongoDB connection using Motor driver
- **CORS Support**: Cross-origin resource sharing configuration
- **Status Check API**: Basic health check and status monitoring endpoints
- **Environment Configuration**: Secure environment variable management
- **Async Operations**: Non-blocking database operations for optimal performance

## Prerequisites

- Python 3.8+
- MongoDB instance (local or remote)
- pip package manager

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
Create a `.env` file in the backend directory with:
```
MONGO_URL=mongodb://localhost:27017
DB_NAME=your_database_name
CORS_ORIGINS=http://localhost:3000,https://your-frontend-domain.com
```

## Usage

### Development
```bash
uvicorn server:app --reload --host 0.0.0.0 --port 8001
```

### Production
```bash
uvicorn server:app --host 0.0.0.0 --port 8001
```

## API Endpoints

### Health Check
- **GET** `/api/` - Returns a simple "Hello World" message

### Status Management
- **POST** `/api/status` - Create a new status check entry
- **GET** `/api/status` - Retrieve all status check entries

## Project Structure

```
backend/
├── server.py          # Main FastAPI application
├── requirements.txt   # Python dependencies
├── .env              # Environment variables (not in repo)
└── README.md         # This file
```

## Dependencies

- **fastapi**: Web framework for building APIs
- **uvicorn**: ASGI server for running FastAPI
- **motor**: Async MongoDB driver
- **pymongo**: MongoDB driver
- **python-dotenv**: Environment variable loader
- **pydantic**: Data validation using Python type hints

## Development

The backend uses:
- **Pydantic models** for request/response validation
- **UUID** for unique identifiers (avoiding MongoDB ObjectId serialization issues)
- **Async/await** patterns for database operations
- **CORS middleware** for frontend integration

---
## Support
Support: **Lucid Design Lab** — contact: **lucidmonitor@gmail.com**
---
