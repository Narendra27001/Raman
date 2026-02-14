from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
from scipy.signal import savgol_filter, find_peaks
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve
import io
import os
import uuid
from datetime import datetime
from typing import Optional

app = FastAPI(title="Raman Spectrum Analyzer API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create directories for storing results
os.makedirs("temp_results", exist_ok=True)

class RamanAnalyzer:
    """Core Raman spectrum analysis functionality"""
    
    @staticmethod
    def load_data(file_content: bytes) -> pd.DataFrame:
        """Load Raman spectrum data from CSV bytes"""
        try:
            df = pd.read_csv(io.BytesIO(file_content))
            if df.shape[1] < 2:
                raise ValueError("CSV must have at least 2 columns (wavenumber and intensity)")
            df.columns = ['wavenumber', 'intensity']
            return df
        except Exception as e:
            raise ValueError(f"Error loading data: {str(e)}")
    
    @staticmethod
    def baseline_correction(intensity: np.ndarray, lam: float = 1e6, 
                          p: float = 0.01, niter: int = 10) -> np.ndarray:
        """
        Apply Asymmetric Least Squares (ALS) baseline correction
        
        Parameters:
        - intensity: The spectrum intensity values
        - lam: Smoothness parameter (lambda), typically 1e2 to 1e9
        - p: Asymmetry parameter, typically 0.001 to 0.1
        - niter: Number of iterations
        
        Returns:
        - baseline: The calculated baseline
        """
        try:
            L = len(intensity)
            D = diags([1, -2, 1], [0, -1, -2], shape=(L, L-2))
            D = lam * D.dot(D.transpose())
            w = np.ones(L)
            W = diags(w, 0, shape=(L, L))
            
            for i in range(niter):
                W.setdiag(w)
                Z = W + D
                z = spsolve(Z, w * intensity)
                w = p * (intensity > z) + (1 - p) * (intensity < z)
            
            return z
        except Exception as e:
            raise ValueError(f"Error in baseline correction: {str(e)}")
    
    @staticmethod
    def smooth_spectrum(intensity: np.ndarray, window_length: int = 11, 
                       polyorder: int = 3) -> np.ndarray:
        """Apply Savitzky-Golay smoothing filter"""
        try:
            if window_length % 2 == 0:
                window_length += 1
            if window_length > len(intensity):
                window_length = len(intensity) if len(intensity) % 2 == 1 else len(intensity) - 1
            smoothed = savgol_filter(intensity, window_length, polyorder)
            return smoothed
        except Exception as e:
            raise ValueError(f"Error in smoothing: {str(e)}")
    
    @staticmethod
    def normalize_spectrum(intensity: np.ndarray) -> np.ndarray:
        """Normalize spectrum to 0-1 range"""
        min_val = np.min(intensity)
        max_val = np.max(intensity)
        if max_val - min_val == 0:
            return intensity
        normalized = (intensity - min_val) / (max_val - min_val)
        return normalized
    
    @staticmethod
    def detect_peaks(wavenumber: np.ndarray, intensity: np.ndarray, 
                    prominence: float = 0.1, distance: int = 10) -> tuple:
        """Detect peaks in the spectrum"""
        try:
            peaks, properties = find_peaks(intensity, prominence=prominence, distance=distance)
            peak_wavenumbers = wavenumber[peaks]
            peak_intensities = intensity[peaks]
            return peaks, peak_wavenumbers, peak_intensities, properties
        except Exception as e:
            raise ValueError(f"Error in peak detection: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Raman Spectrum Analyzer API",
        "version": "2.0",
        "endpoints": {
            "/analyze": "POST - Analyze Raman spectrum data",
            "/health": "GET - Health check"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/analyze")
async def analyze_spectrum(
    file: UploadFile = File(...),
    baseline_lambda: Optional[float] = 1e6,
    baseline_p: Optional[float] = 0.01,
    smooth_window: Optional[int] = 11,
    smooth_polyorder: Optional[int] = 3,
    peak_prominence: Optional[float] = 0.1,
    peak_distance: Optional[int] = 10
):
    """
    Analyze Raman spectrum data
    
    Parameters:
    - file: CSV file with wavenumber and intensity columns
    - baseline_lambda: Lambda parameter for ALS baseline correction (default: 1e6)
    - baseline_p: Asymmetry parameter for ALS baseline correction (default: 0.01)
    - smooth_window: Window length for Savitzky-Golay filter (default: 11)
    - smooth_polyorder: Polynomial order for smoothing (default: 3)
    - peak_prominence: Minimum prominence for peak detection (default: 0.1)
    - peak_distance: Minimum distance between peaks (default: 10)
    """
    try:
        # Read file content
        content = await file.read()
        
        # Initialize analyzer
        analyzer = RamanAnalyzer()
        
        # Load data
        df = analyzer.load_data(content)
        wavenumber = df['wavenumber'].values
        intensity = df['intensity'].values
        
        # Process spectrum
        # Step 1: Apply smoothing to raw spectrum first
        smoothed = analyzer.smooth_spectrum(intensity, smooth_window, smooth_polyorder)
        # Step 2: Apply baseline correction to smoothed spectrum using ALS method
        baseline = analyzer.baseline_correction(smoothed, baseline_lambda, baseline_p)
        corrected = smoothed - baseline
        # Step 3: Normalize the corrected spectrum
        normalized = analyzer.normalize_spectrum(corrected)
        
        # Detect peaks
        peaks, peak_wavenumbers, peak_intensities, properties = analyzer.detect_peaks(
            wavenumber, normalized, peak_prominence, peak_distance
        )
        
        # Generate unique ID for this analysis
        analysis_id = str(uuid.uuid4())
        
        # Create visualization
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        
        # Plot 1: Original spectrum (raw data)
        axes[0, 0].plot(wavenumber, intensity, 'b-', linewidth=1.5)
        axes[0, 0].set_xlabel('Wavenumber (cm⁻¹)', fontsize=10)
        axes[0, 0].set_ylabel('Intensity', fontsize=10)
        axes[0, 0].set_title('Step 1: Original Spectrum (Raw)', fontsize=12, fontweight='bold')
        axes[0, 0].grid(True, alpha=0.3)
        
        # Plot 2: Smoothed spectrum
        axes[0, 1].plot(wavenumber, smoothed, 'r-', linewidth=1.5)
        axes[0, 1].set_xlabel('Wavenumber (cm⁻¹)', fontsize=10)
        axes[0, 1].set_ylabel('Intensity', fontsize=10)
        axes[0, 1].set_title('Step 2: Smoothed Spectrum (SG Filter)', fontsize=12, fontweight='bold')
        axes[0, 1].grid(True, alpha=0.3)
        
        # Plot 3: Baseline corrected (from smoothed)
        axes[1, 0].plot(wavenumber, corrected, 'g-', linewidth=1.5)
        axes[1, 0].set_xlabel('Wavenumber (cm⁻¹)', fontsize=10)
        axes[1, 0].set_ylabel('Intensity', fontsize=10)
        axes[1, 0].set_title('Step 3: Baseline Corrected (from Smoothed)', fontsize=12, fontweight='bold')
        axes[1, 0].grid(True, alpha=0.3)
        
        # Plot 4: Normalized with peaks
        axes[1, 1].plot(wavenumber, normalized, 'purple', linewidth=1.5, label='Normalized')
        axes[1, 1].plot(peak_wavenumbers, peak_intensities, 'ro', markersize=8, label='Peaks')
        axes[1, 1].set_xlabel('Wavenumber (cm⁻¹)', fontsize=10)
        axes[1, 1].set_ylabel('Normalized Intensity', fontsize=10)
        axes[1, 1].set_title('Step 4: Normalized with Detected Peaks', fontsize=12, fontweight='bold')
        axes[1, 1].legend()
        axes[1, 1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        # Save plot
        plot_path = f"temp_results/{analysis_id}_plot.png"
        plt.savefig(plot_path, dpi=150, bbox_inches='tight')
        plt.close()
        
        # Create processed data CSV
        processed_df = pd.DataFrame({
            'wavenumber': wavenumber,
            'original_intensity': intensity,
            'smoothed': smoothed,
            'baseline': baseline,
            'baseline_corrected': corrected,
            'normalized': normalized
        })
        csv_path = f"temp_results/{analysis_id}_processed.csv"
        processed_df.to_csv(csv_path, index=False)
        
        # Prepare peak information
        peak_info = [
            {
                "wavenumber": float(wn),
                "intensity": float(inten),
                "prominence": float(properties['prominences'][i])
            }
            for i, (wn, inten) in enumerate(zip(peak_wavenumbers, peak_intensities))
        ]
        
        # Return analysis results
        return JSONResponse({
            "success": True,
            "analysis_id": analysis_id,
            "summary": {
                "total_points": len(wavenumber),
                "wavenumber_range": [float(wavenumber.min()), float(wavenumber.max())],
                "intensity_range": [float(intensity.min()), float(intensity.max())],
                "peaks_detected": len(peaks)
            },
            "peaks": peak_info,
            "files": {
                "plot": f"/download/plot/{analysis_id}",
                "csv": f"/download/csv/{analysis_id}"
            }
        })
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/download/plot/{analysis_id}")
async def download_plot(analysis_id: str):
    """Download analysis plot"""
    plot_path = f"temp_results/{analysis_id}_plot.png"
    if not os.path.exists(plot_path):
        raise HTTPException(status_code=404, detail="Plot not found")
    return FileResponse(plot_path, media_type="image/png", filename=f"raman_analysis_{analysis_id}.png")

@app.get("/download/csv/{analysis_id}")
async def download_csv(analysis_id: str):
    """Download processed data CSV"""
    csv_path = f"temp_results/{analysis_id}_processed.csv"
    if not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="CSV not found")
    return FileResponse(csv_path, media_type="text/csv", filename=f"raman_processed_{analysis_id}.csv")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)