# 💻 Local Development & Testing Guide

This guide explains how to run the AI Tutorial system on your local machine for testing and development.

## 🔗 Local Infrastructure Links

During development, we used the following configuration:

| Component | URL / Port | Description |
|-----------|------------|-------------|
| **AI Backend** | `http://localhost:8001` | The FastAPI service running our AI engines. |
| **Moodle UI** | `http://localhost/moodle` | Your local Moodle installation (standard PHP/Apache). |
| **Health Check** | `http://localhost:8001/health` | Used to verify if the backend is alive. |
| **Status API** | `http://localhost:8001/api/status/{id}` | Used by Moodle JS to track progress. |

## 🛠️ Running Locally

1. **Start the Backend**:
   ```bash
   export PYTHONPATH=$PYTHONPATH:$(pwd)
   python3 backend/backend_service.py
   ```
   *The backend is configured to listen on port 8001 by default.*

2. **Test the Connection**:
   ```bash
   ./test_moodle_plugin.sh http://localhost/moodle http://localhost:8001
   ```

3. **Check Output**:
   All local generation results are stored in:
   - `test_output/`: Final MP4 and PDF files.
   - `backend_service_log.txt`: Real-time debug logs.

## ⚠️ Known Issues & Fixes
- **Port 8001 Busy**: If the port is taken, run `lsof -i :8001` and kill the process.
- **Path Errors**: Ensure you are in the root directory before starting the backend so it can find `main.py` and `poster_generator.py`.
