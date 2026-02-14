# Raman Spectrum Analyzer - React + FastAPI

A modern web application for Raman spectroscopy data analysis with a React frontend and FastAPI backend.

## 🚀 Features

- **Modern Web Interface**: Beautiful, responsive React UI
- **Real-time Analysis**: Upload CSV files and get instant results
- **Advanced Processing**:
  - Baseline correction using spline fitting
  - Savitzky-Golay smoothing
  - Spectrum normalization
  - Automatic peak detection
- **Interactive Visualizations**: Multi-panel plots showing all processing stages
- **Customizable Parameters**: Adjust analysis parameters in real-time
- **Export Results**: Download plots (PNG) and processed data (CSV)

## 📋 Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- npm or yarn

## 🛠️ Installation

### Backend Setup

1. Navigate to the backend directory:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install Node.js dependencies:
```bash
npm install
```

## 🎯 Running the Application

### Start the Backend (Terminal 1)

```bash
cd backend
source venv/bin/activate  # If using virtual environment
python main.py
```

The FastAPI backend will start on `http://localhost:8000`

You can access the API documentation at `http://localhost:8000/docs`

### Start the Frontend (Terminal 2)

```bash
cd frontend
npm run dev
```

The React frontend will start on `http://localhost:3000` and open automatically in your browser.

## 📖 Usage

1. **Upload Data**: Click "Choose CSV File" and select your Raman spectrum data (CSV format with wavenumber and intensity columns)

2. **Adjust Parameters** (optional):
   - Baseline Smoothness: Controls baseline correction (default: 1000)
   - Smooth Window: Window size for Savitzky-Golay filter (default: 11)
   - Polynomial Order: Polynomial order for smoothing (default: 3)
   - Peak Prominence: Minimum prominence for peak detection (default: 0.1)
   - Peak Distance: Minimum distance between peaks (default: 10)

3. **Analyze**: Click "🚀 Analyze Spectrum" to process your data

4. **View Results**:
   - Summary statistics
   - Multi-panel visualization showing:
     - Original spectrum
     - Baseline corrected spectrum
     - Smoothed spectrum
     - Normalized spectrum with detected peaks
   - Detailed peak information table

5. **Export**: Download the analysis plot or processed data CSV

## 📁 Project Structure

```
.
├── backend/
│   ├── main.py              # FastAPI application
│   ├── requirements.txt     # Python dependencies
│   └── temp_results/        # Temporary storage for results
├── frontend/
│   ├── src/
│   │   ├── App.jsx         # Main React component
│   │   ├── App.css         # Styles
│   │   ├── main.jsx        # React entry point
│   │   └── index.css       # Global styles
│   ├── index.html          # HTML template
│   ├── package.json        # Node.js dependencies
│   └── vite.config.js      # Vite configuration
├── sample_raman_data.csv   # Sample data file
└── README_NEW.md           # This file
```

## 🔌 API Endpoints

### `GET /`
Root endpoint with API information

### `GET /health`
Health check endpoint

### `POST /analyze`
Analyze Raman spectrum data

**Parameters:**
- `file`: CSV file (required)
- `baseline_smoothness`: Float (default: 1000)
- `smooth_window`: Integer (default: 11)
- `smooth_polyorder`: Integer (default: 3)
- `peak_prominence`: Float (default: 0.1)
- `peak_distance`: Integer (default: 10)

**Response:**
```json
{
  "success": true,
  "analysis_id": "uuid",
  "summary": {
    "total_points": 191,
    "wavenumber_range": [200, 2100],
    "intensity_range": [85.8, 1018495.4],
    "peaks_detected": 3
  },
  "peaks": [...],
  "files": {
    "plot": "/download/plot/{analysis_id}",
    "csv": "/download/csv/{analysis_id}"
  }
}
```

### `GET /download/plot/{analysis_id}`
Download analysis plot (PNG)

### `GET /download/csv/{analysis_id}`
Download processed data (CSV)

## 📊 CSV File Format

Your input CSV should have at least 2 columns:

```csv
Wavenumber,Intensity
200,120.5
210,125.3
220,130.8
...
```

The first column should be wavenumber (cm⁻¹) and the second column should be intensity values.

## 🧪 Testing with Sample Data

A sample Raman spectrum file (`sample_raman_data.csv`) is included in the root directory. Use this to test the application.

## 🛠️ Development

### Backend Development

The backend uses:
- **FastAPI**: Modern Python web framework
- **Pandas**: Data manipulation
- **NumPy**: Numerical computations
- **Matplotlib**: Plotting
- **SciPy**: Signal processing and peak detection

### Frontend Development

The frontend uses:
- **React**: UI library
- **Vite**: Build tool and dev server
- **Axios**: HTTP client
- **CSS3**: Modern styling with gradients and animations

## 🐛 Troubleshooting

### Backend Issues

**Port already in use:**
```bash
# Change port in backend/main.py
uvicorn.run(app, host="0.0.0.0", port=8001)  # Use different port
```

**Module not found:**
```bash
# Ensure virtual environment is activated and dependencies are installed
pip install -r requirements.txt
```

### Frontend Issues

**Port already in use:**
```bash
# Change port in frontend/vite.config.js
server: { port: 3001 }
```

**CORS errors:**
- Ensure backend is running on port 8000
- Check CORS configuration in `backend/main.py`

## 📝 License

This project is provided for educational and research purposes.

## 👥 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## 🙏 Acknowledgments

Based on the original Raman Spectral Analyzer with enhanced web interface and modern architecture.