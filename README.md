# Full-Stack Application Suite

A comprehensive full-stack web application built with modern technologies, featuring a React frontend and FastAPI backend with MongoDB integration.

## Architecture

- **Frontend**: React.js with advanced UI components and Tailwind CSS styling
- **Backend**: FastAPI with async MongoDB integration
- **Database**: MongoDB for data persistence
- **Development Tools**: Automated build and release system

## Projects

### Frontend (`/frontend`)
- React.js application with modern hooks and state management
- Tailwind CSS for responsive styling
- Radix UI components for accessible interface elements
- React Router for navigation
- Axios for API communication

### Backend (`/backend`)
- FastAPI framework for high-performance APIs
- Async MongoDB integration with Motor driver
- CORS-enabled for frontend communication
- Environment-based configuration
- RESTful API design

### Build Tools (`/tools`)
- Automated release packaging system
- README normalization and contact standardization
- Multi-project ZIP generation with checksums
- Build process automation for different project types

## Quick Start

### Prerequisites
- Node.js 14+ and Yarn
- Python 3.8+
- MongoDB instance

### Installation

1. **Frontend Setup**:
```bash
cd frontend
yarn install
yarn start
```

2. **Backend Setup**:
```bash
cd backend
pip install -r requirements.txt
uvicorn server:app --reload --host 0.0.0.0 --port 8001
```

3. **Environment Configuration**:
- Frontend: Configure `REACT_APP_BACKEND_URL` in `/frontend/.env`
- Backend: Configure `MONGO_URL` and `DB_NAME` in `/backend/.env`

## Release System

The project includes an automated release system (`/tools/pack_release.py`) that:

- Scans for all projects in the workspace
- Normalizes README files with standardized contact information
- Builds projects when build scripts are available
- Creates distribution-ready ZIP files
- Generates SHA256 checksums for integrity verification
- Produces comprehensive release reports

### Using the Release System

```bash
cd /app
python tools/pack_release.py
```

This will create a `/release` directory with:
- Individual project ZIP files
- `CHECKSUMS.txt` with SHA256 hashes
- `RELEASE_REPORT.md` with package details

## Features

- **Modern Web Stack**: Latest React, FastAPI, and MongoDB
- **Async Operations**: Non-blocking backend operations
- **Responsive Design**: Mobile-first Tailwind CSS approach
- **Type Safety**: Pydantic models for API validation
- **Development Tools**: Hot reload for both frontend and backend
- **Production Ready**: Optimized builds and deployment configurations

## Development Workflow

1. Make changes to frontend or backend code
2. Test locally using development servers
3. Run the release system to package for distribution
4. Deploy using the generated ZIP files

---
## Support
Support: **Lucid Design Lab** — contact: **lucidmonitor@gmail.com**
---
