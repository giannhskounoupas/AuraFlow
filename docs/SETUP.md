# Setup Guide - AuraFlow

## Προαπαιτούμενα

- Python 3.11+
- Docker & Docker Compose
- Node.js 18+ (για frontend, προαιρετικό)

## Εγκατάσταση

### 1. Clone το repository

```bash
git clone <repository-url>
cd AuraFlow
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your configuration
```

### 3. Generate gRPC Code

```bash
# Install grpcio-tools if not already installed
pip install grpcio-tools

# Generate Python code from .proto files
python -m grpc_tools.protoc -I./proto --python_out=./proto --grpc_python_out=./proto ./proto/traffic_control.proto
```

### 4. Download YOLO Model

```bash
# Create models directory
mkdir -p models

# The YOLO model will be downloaded automatically on first run
# Or download manually:
# wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt -O models/yolov8n.pt
```

### 5. Docker Compose (Recommended)

```bash
# From project root
docker-compose up -d

# This will start:
# - PostgreSQL
# - InfluxDB
# - Redis
# - Backend API
```

### 6. Manual Database Setup

If running without Docker:

```bash
# PostgreSQL
createdb auraflow

# Run migrations (when available)
alembic upgrade head

# InfluxDB setup
# Follow InfluxDB documentation for setup
```

### 7. Run Backend

```bash
cd backend

# Development mode
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## API Endpoints

Once running, access:

- **API Documentation**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

## gRPC Server

The gRPC server runs on port `50051` by default.

## Testing

```bash
# Run tests
pytest

# With coverage
pytest --cov=services --cov-report=html
```

## Troubleshooting

### Port Already in Use

If port 8000 or 50051 is already in use, change them in `.env`:

```
PORT=8001
GRPC_PORT=50052
```

### Database Connection Issues

Ensure PostgreSQL is running and credentials in `.env` are correct.

### YOLO Model Not Found

The model will be downloaded automatically on first use. Ensure internet connection or download manually.

