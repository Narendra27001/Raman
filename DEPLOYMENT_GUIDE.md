# Deployment Guide - Raman Spectrum Analyzer

## Quick Start

### Option 1: Using the Startup Script (Recommended)

```bash
./start.sh
```

This will automatically:
- Install all dependencies
- Start the backend server
- Start the frontend server
- Open the application in your browser

### Option 2: Manual Start

#### Terminal 1 - Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

#### Terminal 2 - Frontend
```bash
cd frontend
npm install
npm run dev
```

## Accessing the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Testing the Application

1. Open http://localhost:3000 in your browser
2. Click "Choose CSV File" and select `sample_raman_data.csv` from the root directory
3. Click "🚀 Analyze Spectrum"
4. View the results and download the plot or CSV

## Architecture Overview

```
┌─────────────────┐         ┌─────────────────┐
│  React Frontend │ ◄─────► │  FastAPI Backend│
│  (Port 3000)    │  HTTP   │  (Port 8000)    │
└─────────────────┘         └─────────────────┘
                                     │
                                     ▼
                            ┌─────────────────┐
                            │  Data Processing│
                            │  - NumPy        │
                            │  - SciPy        │
                            │  - Matplotlib   │
                            └─────────────────┘
```

## API Workflow

1. User uploads CSV file via React frontend
2. Frontend sends file to `/analyze` endpoint
3. Backend processes the data:
   - Loads CSV data
   - Applies baseline correction
   - Smooths the spectrum
   - Normalizes intensity
   - Detects peaks
   - Generates visualization
4. Backend returns analysis results with unique ID
5. Frontend displays results and provides download links

## File Storage

Temporary files are stored in `backend/temp_results/`:
- `{analysis_id}_plot.png`: Analysis visualization
- `{analysis_id}_processed.csv`: Processed data

These files are generated on-demand and can be cleaned up periodically.

## Environment Variables (Optional)

You can customize the application by setting environment variables:

### Backend
```bash
export API_HOST=0.0.0.0
export API_PORT=8000
```

### Frontend
```bash
export VITE_API_URL=http://localhost:8000
```

## Production Deployment

### Backend (FastAPI)

For production, use a production ASGI server:

```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app --bind 0.0.0.0:8000
```

### Frontend (React)

Build the production bundle:

```bash
cd frontend
npm run build
```

Serve the `dist` folder with a web server (nginx, Apache, etc.)

## Docker Deployment (Optional)

Create `Dockerfile` for backend:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["python", "main.py"]
```

Create `Dockerfile` for frontend:
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ .
RUN npm run build
FROM nginx:alpine
COPY --from=0 /app/dist /usr/share/nginx/html
```

## Troubleshooting

### Backend won't start
- Check if port 8000 is available: `lsof -i :8000`
- Verify Python version: `python3 --version` (should be 3.8+)
- Check dependencies: `pip list`

### Frontend won't start
- Check if port 3000 is available: `lsof -i :3000`
- Verify Node.js version: `node --version` (should be 16+)
- Clear cache: `rm -rf node_modules && npm install`

### CORS errors
- Ensure backend is running on port 8000
- Check CORS configuration in `backend/main.py`
- Verify frontend is accessing correct API URL

### Analysis fails
- Check CSV file format (must have 2 columns)
- Verify file is not corrupted
- Check backend logs for error messages

## Performance Optimization

### Backend
- Use caching for repeated analyses
- Implement file cleanup for old results
- Use async processing for large files

### Frontend
- Implement lazy loading for large result sets
- Add loading indicators for better UX
- Cache analysis results in browser

## Security Considerations

- Validate file uploads (size, type)
- Implement rate limiting
- Add authentication for production use
- Sanitize file names
- Set up HTTPS in production

## Monitoring

Monitor the application using:
- Backend logs: Check console output
- API metrics: Use `/health` endpoint
- Frontend errors: Check browser console

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review API documentation at http://localhost:8000/docs
3. Check application logs