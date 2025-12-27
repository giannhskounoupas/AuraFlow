# AuraFlow Frontend

Control Center Dashboard for AuraFlow Smart Traffic Management System

## Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend will run on http://localhost:3000 (or port specified by Vite)

## Structure

```
frontend/
├── src/
│   ├── components/     # React components
│   ├── store/          # Redux store
│   ├── services/       # API clients
│   ├── hooks/          # Custom React hooks
│   ├── types/          # TypeScript types
│   └── utils/          # Utility functions
```

## Features

- Real-time traffic monitoring via WebSockets
- Interactive map with intersection status
- Traffic statistics and analytics
- Manual override controls (for operators)
- Authentication and authorization

