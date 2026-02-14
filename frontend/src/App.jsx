import React, { useState } from 'react'
import axios from 'axios'
import './App.css'

const API_BASE_URL = 'http://localhost:8000'

function App() {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [parameters, setParameters] = useState({
    baseline_lambda: 1000000,
    baseline_p: 0.01,
    baseline_smoothness: 1000,
    smooth_window: 11,
    smooth_polyorder: 3,
    peak_prominence: 0.1,
    peak_distance: 10
  })

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0]
    if (selectedFile && selectedFile.type === 'text/csv') {
      setFile(selectedFile)
      setError(null)
      setResult(null)
    } else {
      setError('Please select a valid CSV file')
      setFile(null)
    }
  }

  const handleParameterChange = (param, value) => {
    setParameters(prev => ({
      ...prev,
      [param]: parseFloat(value) || 0
    }))
  }

  const handleAnalyze = async () => {
    if (!file) {
      setError('Please select a file first')
      return
    }

    setLoading(true)
    setError(null)
    setResult(null)

    const formData = new FormData()
    formData.append('file', file)
    formData.append('baseline_lambda', parameters.baseline_lambda)
    formData.append('baseline_p', parameters.baseline_p)
    formData.append('baseline_smoothness', parameters.baseline_smoothness)
    formData.append('smooth_window', parameters.smooth_window)
    formData.append('smooth_polyorder', parameters.smooth_polyorder)
    formData.append('peak_prominence', parameters.peak_prominence)
    formData.append('peak_distance', parameters.peak_distance)

    try {
      const response = await axios.post(`${API_BASE_URL}/analyze`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      setResult(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred during analysis')
    } finally {
      setLoading(false)
    }
  }

  const downloadFile = (type) => {
    if (!result) return
    const url = type === 'plot' 
      ? `${API_BASE_URL}${result.files.plot}`
      : `${API_BASE_URL}${result.files.csv}`
    window.open(url, '_blank')
  }

  return (
    <div className="App">
      <header className="header">
        <h1>🔬 Raman Spectrum Analyzer</h1>
        <p>Advanced spectroscopy analysis with real-time processing</p>
      </header>

      <div className="container">
        <div className="upload-section">
          <div className="card">
            <h2>📁 Upload Spectrum Data</h2>
            <div className="file-input-wrapper">
              <input
                type="file"
                accept=".csv"
                onChange={handleFileChange}
                id="file-input"
                className="file-input"
              />
              <label htmlFor="file-input" className="file-label">
                {file ? file.name : 'Choose CSV File'}
              </label>
            </div>
            {file && <p className="file-info">✓ File selected: {file.name}</p>}
          </div>

          <div className="card">
            <h2>⚙️ Analysis Parameters</h2>
            <div className="parameters">
              <div className="param-group">
                <label>
                  Baseline Lambda
                  <input
                    type="number"
                    value={parameters.baseline_lambda}
                    onChange={(e) => handleParameterChange('baseline_lambda', e.target.value)}
                    step="100000"
                    min="100"
                    max="10000000"
                  />
                </label>
              </div>
              <div className="param-group">
                <label>
                  Baseline Asymmetry (p)
                  <input
                    type="number"
                    value={parameters.baseline_p}
                    onChange={(e) => handleParameterChange('baseline_p', e.target.value)}
                    step="0.001"
                    min="0.001"
                    max="0.5"
                  />
                </label>
              </div>
              <div className="param-group">
                <label>
                  Baseline Smoothness
                  <input
                    type="number"
                    value={parameters.baseline_smoothness}
                    onChange={(e) => handleParameterChange('baseline_smoothness', e.target.value)}
                    step="100"
                  />
                </label>
              </div>
              <div className="param-group">
                <label>
                  Smooth Window
                  <input
                    type="number"
                    value={parameters.smooth_window}
                    onChange={(e) => handleParameterChange('smooth_window', e.target.value)}
                    step="2"
                  />
                </label>
              </div>
              <div className="param-group">
                <label>
                  Polynomial Order
                  <input
                    type="number"
                    value={parameters.smooth_polyorder}
                    onChange={(e) => handleParameterChange('smooth_polyorder', e.target.value)}
                    step="1"
                  />
                </label>
              </div>
              <div className="param-group">
                <label>
                  Peak Prominence
                  <input
                    type="number"
                    value={parameters.peak_prominence}
                    onChange={(e) => handleParameterChange('peak_prominence', e.target.value)}
                    step="0.01"
                  />
                </label>
              </div>
              <div className="param-group">
                <label>
                  Peak Distance
                  <input
                    type="number"
                    value={parameters.peak_distance}
                    onChange={(e) => handleParameterChange('peak_distance', e.target.value)}
                    step="1"
                  />
                </label>
              </div>
            </div>
          </div>

          <button
            className="analyze-button"
            onClick={handleAnalyze}
            disabled={!file || loading}
          >
            {loading ? '⏳ Analyzing...' : '🚀 Analyze Spectrum'}
          </button>

          {error && (
            <div className="error-message">
              ⚠️ {error}
            </div>
          )}
        </div>

        {result && (
          <div className="results-section">
            <div className="card">
              <h2>📊 Analysis Results</h2>
              <div className="summary">
                <div className="summary-item">
                  <span className="label">Total Data Points:</span>
                  <span className="value">{result.summary.total_points}</span>
                </div>
                <div className="summary-item">
                  <span className="label">Wavenumber Range:</span>
                  <span className="value">
                    {result.summary.wavenumber_range[0].toFixed(2)} - {result.summary.wavenumber_range[1].toFixed(2)} cm⁻¹
                  </span>
                </div>
                <div className="summary-item">
                  <span className="label">Intensity Range:</span>
                  <span className="value">
                    {result.summary.intensity_range[0].toFixed(2)} - {result.summary.intensity_range[1].toFixed(2)}
                  </span>
                </div>
                <div className="summary-item">
                  <span className="label">Peaks Detected:</span>
                  <span className="value highlight">{result.summary.peaks_detected}</span>
                </div>
              </div>
            </div>

            <div className="card">
              <h2>📈 Visualization</h2>
              <img
                src={`${API_BASE_URL}${result.files.plot}`}
                alt="Raman Spectrum Analysis"
                className="result-image"
              />
            </div>

            {result.peaks.length > 0 && (
              <div className="card">
                <h2>🎯 Detected Peaks</h2>
                <div className="peaks-table-wrapper">
                  <table className="peaks-table">
                    <thead>
                      <tr>
                        <th>#</th>
                        <th>Wavenumber (cm⁻¹)</th>
                        <th>Intensity</th>
                        <th>Prominence</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.peaks.map((peak, index) => (
                        <tr key={index}>
                          <td>{index + 1}</td>
                          <td>{peak.wavenumber.toFixed(2)}</td>
                          <td>{peak.intensity.toFixed(4)}</td>
                          <td>{peak.prominence.toFixed(4)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            <div className="download-buttons">
              <button className="download-button" onClick={() => downloadFile('plot')}>
                📥 Download Plot
              </button>
              <button className="download-button" onClick={() => downloadFile('csv')}>
                📥 Download CSV
              </button>
            </div>
          </div>
        )}
      </div>

      <footer className="footer">
        <p>Powered by FastAPI & React | Raman Spectroscopy Analysis Tool</p>
      </footer>
    </div>
  )
}

export default App