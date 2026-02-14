# Raman Spectral Analyzer

A comprehensive GUI application for Raman spectroscopy data analysis with advanced signal processing and peak fitting capabilities.

## Features

### Data Import/Export
- **Import CSV**: Load Raman spectrum data from CSV files (wavenumber, intensity format)
- **Export Spectrum**: Save analyzed spectra as PNG or JPEG images (300 DPI)
- **Export Data**: Export processed data and peak information to CSV format

### Signal Processing
- **Savitzky-Golay Smoothing**: Reduce noise while preserving peak shapes
  - Adjustable window size (must be odd number)
  - Adjustable polynomial order
  - Default: window=11, order=3

- **Baseline Correction**: Remove fluorescence background using Asymmetric Least Squares (ALS) algorithm
  - Lambda parameter: Controls smoothness (default: 1e6)
  - p-value parameter: Asymmetry parameter (default: 0.01)

### Peak Analysis
- **Peak Identification**: Automatically detect peaks in the spectrum
  - Adjustable height threshold (relative to maximum intensity)
  - Prominence-based detection
  - Visual peak markers with wavenumber labels

- **Deconvolution**: Decompose overlapping peaks into individual components
  - Automatic fitting of multiple Gaussian components
  - Visual display of individual fitted peaks

### Peak Fitting
Three different fitting functions available:
- **Gaussian Fit**: Best for symmetric peaks
- **Lorentzian Fit**: Better for broader peaks with extended tails
- **Voigt Fit**: Combination of Gaussian and Lorentzian (most flexible)

## Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Setup

1. Clone or download this repository

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

The following packages will be installed:
- numpy (≥1.21.0): Numerical computations
- pandas (≥1.3.0): Data handling
- matplotlib (≥3.4.0): Plotting
- scipy (≥1.7.0): Signal processing and optimization

## Usage

### Starting the Application

Run the application using:
```bash
python raman_analyzer.py
```

### Workflow

1. **Import Data**
   - Click "Import CSV" button
   - Select your CSV file (first column: wavenumber, second column: intensity)
   - The spectrum will be displayed automatically

2. **Apply Smoothing (Optional)**
   - Adjust SG Window and SG Order parameters if needed
   - Click "Apply Smoothing" button
   - The smoothed spectrum will overlay the original

3. **Baseline Correction (Optional)**
   - Adjust Lambda and p-value parameters if needed
   - Click "Baseline Correction" button
   - The baseline will be subtracted from the spectrum

4. **Identify Peaks**
   - Adjust Peak Height threshold (0.0 to 1.0, relative to max intensity)
   - Click "Identify Peaks" button
   - Peaks will be marked with red dots and labeled with wavenumbers

5. **Perform Analysis**
   - **Deconvolution**: Automatically fits all identified peaks with Gaussian functions
   - **Peak Fitting**: Choose Gaussian, Lorentzian, or Voigt fitting for all peaks

6. **Export Results**
   - Export spectrum as PNG or JPEG for publications
   - Export processed data and peak information as CSV

7. **Reset** (if needed)
   - Click "Reset to Original" to start over with the original data

### Sample Data

A sample Raman spectrum file (`sample_raman_data.csv`) is included for testing. This synthetic data contains:
- Wavenumber range: 200-2100 cm⁻¹
- Multiple peaks with varying intensities
- Baseline offset for testing baseline correction

## CSV File Format

### Input Format
Your CSV file should have at least 2 columns:
```
Wavenumber,Intensity
200,120.5
210,125.3
220,130.8
...
```

### Output Format
The exported CSV contains:
- Original wavenumber and intensity
- Processed intensity (after smoothing/baseline correction)
- Baseline values (if baseline correction was applied)
- Identified peak positions and intensities (in separate section)

## Tips for Best Results

### Smoothing
- Start with default parameters (window=11, order=3)
- Increase window size for noisier data
- Keep order between 2-5 (higher orders may introduce artifacts)
- Window size must be larger than polynomial order + 1

### Baseline Correction
- Lambda: Higher values (1e6-1e8) for smoother baselines
- p-value: Lower values (0.001-0.01) for asymmetric correction
- Apply baseline correction after smoothing for best results

### Peak Identification
- Start with height threshold of 0.1 (10% of max intensity)
- Increase threshold to detect only major peaks
- Decrease threshold to detect minor peaks
- Ensure baseline is corrected before peak identification

### Peak Fitting
- Always identify peaks before fitting
- Gaussian: Best for most Raman peaks
- Lorentzian: Use for broader peaks or pressure-broadened spectra
- Voigt: Most accurate but computationally intensive

## Troubleshooting

### "Window size must be larger than polynomial order"
- Increase the SG Window value or decrease SG Order

### "Please identify peaks first!"
- Run peak identification before deconvolution or fitting

### No peaks detected
- Lower the Peak Height threshold
- Ensure baseline correction has been applied
- Check if data is properly loaded

### Poor fitting results
- Try different fitting functions (Gaussian, Lorentzian, Voigt)
- Adjust peak identification threshold
- Ensure proper baseline correction

## Technical Details

### Algorithms Implemented

1. **Savitzky-Golay Filter**: Polynomial smoothing that preserves peak shapes
2. **Asymmetric Least Squares (ALS)**: Iterative baseline correction algorithm
3. **Peak Detection**: scipy.signal.find_peaks with height and prominence criteria
4. **Curve Fitting**: Non-linear least squares optimization (scipy.optimize.curve_fit)

### Mathematical Functions

- **Gaussian**: I(ν) = A × exp(-(ν - ν₀)² / (2σ²))
- **Lorentzian**: I(ν) = A × γ² / ((ν - ν₀)² + γ²)
- **Voigt**: Convolution of Gaussian and Lorentzian profiles

## License

This software is provided as-is for educational and research purposes.

## Author

Created for Raman spectroscopy data analysis and visualization.

## Version

1.0.0 - Initial release with full feature set