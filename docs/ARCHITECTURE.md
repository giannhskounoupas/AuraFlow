# AuraFlow Architecture

## Overview

AuraFlow είναι ένα distributed system που αποτελείται από πολλά layers:

```
┌─────────────────────────────────────────────────────────────┐
│                    Control Center (Frontend)                 │
│                  React SPA + WebSockets                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ HTTP/WebSocket
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                    API Layer (FastAPI)                       │
│              REST API + Authentication                       │
└──────────────────────┬──────────────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
┌───────▼──────┐ ┌─────▼──────┐ ┌─────▼──────┐
│   Decision   │ │ Computer   │ │  Traffic   │
│   Engine     │ │  Vision    │ │  Control   │
│  (RL Agent)  │ │  (YOLO)    │ │  (gRPC)    │
└───────┬──────┘ └─────┬──────┘ └─────┬──────┘
        │              │              │
        └──────────────┼──────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
┌───────▼──────┐ ┌─────▼──────┐ ┌─────▼──────┐
│ PostgreSQL   │ │  InfluxDB  │ │   Redis    │
│  (Metadata)  │ │ (Time-Series)│  (Cache)   │
└──────────────┘ └─────────────┘ └────────────┘
```

## Components

### 1. Computer Vision Module

**Purpose**: Ανίχνευση οχημάτων από camera streams

**Technology**: 
- YOLO v8 (Ultralytics)
- OpenCV για image processing
- Custom tracking για vehicle counting

**Output**: 
- Vehicle counts per direction
- Queue length (stopped vehicles)
- Moving vehicle count

### 2. Decision Engine

**Purpose**: Λήψη αποφάσεων για traffic light control

**Technology**:
- Reinforcement Learning (Deep Q-Network)
- Greedy algorithm (fallback)

**Input**: Vehicle counts από Computer Vision
**Output**: Traffic light state changes

### 3. Traffic Control Service (gRPC)

**Purpose**: Low-latency communication με traffic controllers (PLCs)

**Features**:
- Update traffic light states
- Emergency overrides
- Real-time state monitoring
- Network coordination

### 4. REST API (FastAPI)

**Purpose**: HTTP API για Control Center

**Endpoints**:
- `/api/v1/intersections` - Intersection management
- `/api/v1/monitoring` - Statistics & real-time data
- `/api/v1/auth` - Authentication

### 5. Frontend (React)

**Purpose**: Control Center Dashboard

**Features**:
- Real-time monitoring (WebSockets)
- Interactive maps
- Manual overrides
- Analytics & reports

## Data Flow

### Normal Operation

1. Camera streams → Computer Vision Module
2. Computer Vision → Vehicle counts → Decision Engine
3. Decision Engine → Decision → Traffic Control Service (gRPC)
4. Traffic Control Service → PLC → Physical traffic lights
5. State updates → Redis Cache → REST API → Frontend

### Emergency Override

1. Emergency signal (ambulance detection or manual) → Traffic Control Service
2. Immediate green light for emergency direction
3. All other directions → Red
4. State broadcasted to all connected clients

## Security

- **Authentication**: OAuth2 + JWT tokens
- **Authorization**: Role-based (super_admin, operator, maintenance)
- **Encryption**: TLS for all communications
- **GDPR**: Automatic blurring of faces and license plates
- **Video Retention**: 24 hours maximum

## Performance Requirements

- **Latency**: < 500ms from detection to light change
- **Throughput**: Process multiple intersections simultaneously
- **Availability**: 99.9% uptime
- **Scalability**: Horizontal scaling for new intersections

## Deployment

- **Development**: Docker Compose
- **Production**: Kubernetes (recommended)
- **Edge Computing**: NVIDIA Jetson Orin for on-site processing

