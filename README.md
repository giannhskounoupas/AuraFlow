# AuraFlow - Έξυπνο Σύστημα Διαχείρισης Κυκλοφορίας με AI

## 🎯 Περιγραφή

Το AuraFlow είναι ένα δυναμικό, αυτοπροσαρμοζόμενο σύστημα διαχείρισης κυκλοφορίας που χρησιμοποιεί Τεχνητή Νοημοσύνη για τη βελτιστοποίηση της ροής οχημάτων σε πραγματικό χρόνο. Το σύστημα μετατρέπει τα παραδοσιακά στατικά φανάρια σε "έξυπνες διασταυρώσεις" που προσαρμόζονται δυναμικά στις συνθήκες της κυκλοφορίας.

## 🏗️ Αρχιτεκτονική

### Επίπεδα Συστήματος

1. **Perception Layer** (Επίπεδο Αντίληψης)
   - Κάμερες υψηλής ανάλυσης
   - Computer Vision με YOLO
   - Ανίχνευση οχημάτων και πεζών

2. **Processing Layer** (Επίπεδο Επεξεργασίας)
   - Edge Computing (NVIDIA Jetson Orin)
   - Deep Reinforcement Learning
   - Real-time decision making

3. **Control Layer** (Επίπεδο Ελέγχου)
   - gRPC επικοινωνία με PLC
   - Δυναμική αλλαγή φαναριών
   - Network coordination

## 🚀 Τεχνολογίες

### Backend
- **Python 3.11+**
- **FastAPI** - REST API για Κέντρο Ελέγχου
- **gRPC** - Low-latency επικοινωνία με traffic controllers
- **OpenCV & YOLO** - Computer Vision
- **TensorFlow/PyTorch** - Reinforcement Learning
- **SQLAlchemy** - ORM
- **Redis** - Caching

### Frontend
- **React 18+**
- **TypeScript**
- **Redux** - State management
- **WebSockets** - Real-time updates
- **Map libraries** - Live traffic visualization

### Databases
- **PostgreSQL** - Equipment & User management
- **InfluxDB** - Time-series traffic data
- **Elasticsearch** - Historical data search

### Infrastructure
- **Docker & Docker Compose**
- **Kubernetes** (optional, for production)
- **5G/Fiber** - Network connectivity

## 📁 Δομή Project

```
AuraFlow/
├── backend/
│   ├── services/
│   │   ├── computer_vision/    # YOLO & vehicle detection
│   │   ├── traffic_control/    # gRPC service
│   │   ├── decision_engine/    # Reinforcement Learning
│   │   └── api/                # FastAPI REST endpoints
│   ├── models/                 # Database models
│   ├── schemas/                # Pydantic schemas
│   ├── utils/                  # Helper functions
│   └── proto/                  # gRPC protobuf definitions
├── frontend/
│   ├── src/
│   │   ├── components/         # React components
│   │   ├── store/              # Redux store
│   │   ├── services/           # API clients
│   │   └── hooks/              # Custom hooks
├── infrastructure/
│   ├── docker/                 # Dockerfiles
│   ├── k8s/                    # Kubernetes configs
│   └── scripts/                # Deployment scripts
└── docs/                       # Documentation
```

## 🔐 Security & Compliance

- **OAuth2** - Authentication
- **Biometrics** - Secure operator access
- **GDPR Compliance** - Automatic face/license plate blur
- **TLS Encryption** - End-to-end security
- **VPN** - Camera-server communication

## 📊 KPIs & Success Metrics

- Μείωση μέσου χρόνου διαδρομής
- Μείωση εκπομπών CO2
- Μείωση αριθμού ατυχημάτων
- Latency < 500ms (Action Loop)

## 🛠️ Εγκατάσταση & Εκκίνηση

Δείτε το `docs/SETUP.md` για οδηγίες εγκατάστασης.

## 📝 License & Copyright

**Copyright (c) 2024 Ioannis Nektarios Kounoupas. All Rights Reserved.**

This software is protected by copyright and is made available under a custom license 
with revenue sharing terms. See the [LICENSE](LICENSE) file for full details.

### Summary of License Terms:

- ✅ **Free for personal, educational, and research use**
- ✅ **Open source for study and learning purposes**
- ⚠️ **Commercial use requires a revenue sharing agreement (30% to copyright holder)**
- ❌ **Redistribution or sale without written permission is prohibited**

### Commercial Use:

If you intend to use this software commercially (including selling, licensing, or 
monetizing it or any derivative works), you **MUST**:

1. Contact the copyright holder before commencing commercial activities
2. Enter into a written revenue sharing agreement
3. Pay 30% of all revenue/profits derived from commercial use
4. Provide monthly financial reports

**For commercial licensing inquiries, please contact:** giannhskounoupas@gmail.com

See [LICENSE](LICENSE) and [COPYRIGHT](COPYRIGHT) files for complete terms.

