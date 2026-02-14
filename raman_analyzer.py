import matplotlib
matplotlib.use('TkAgg')  # Set backend before importing pyplot

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from scipy.signal import savgol_filter, find_peaks
from scipy.optimize import curve_fit
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve
import os


class RamanAnalyzerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Raman Spectral Analyzer")
        self.root.geometry("1400x900")
        
        # Data storage
        self.wavenumber = None
        self.intensity = None
        self.processed_intensity = None
        self.baseline = None
        self.peaks = None
        self.fitted_curves = []
        
        # Create main layout
        self.create_widgets()
        
    def create_widgets(self):
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # Left panel - Controls
        control_frame = ttk.LabelFrame(main_frame, text="Controls", padding="10")
        control_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Import/Export section
        io_frame = ttk.LabelFrame(control_frame, text="Import/Export", padding="10")
        io_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(io_frame, text="Import CSV", command=self.import_csv).grid(row=0, column=0, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(io_frame, text="Export Spectrum (PNG)", command=self.export_spectrum_png).grid(row=1, column=0, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(io_frame, text="Export Spectrum (JPEG)", command=self.export_spectrum_jpeg).grid(row=2, column=0, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(io_frame, text="Export Data (CSV)", command=self.export_data_csv).grid(row=3, column=0, pady=5, sticky=(tk.W, tk.E))
        
        # Preprocessing section
        preprocess_frame = ttk.LabelFrame(control_frame, text="Preprocessing", padding="10")
        preprocess_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # Savitzky-Golay parameters
        ttk.Label(preprocess_frame, text="SG Window:").grid(row=0, column=0, sticky=tk.W)
        self.sg_window = ttk.Entry(preprocess_frame, width=10)
        self.sg_window.insert(0, "11")
        self.sg_window.grid(row=0, column=1, padx=5)
        
        ttk.Label(preprocess_frame, text="SG Order:").grid(row=1, column=0, sticky=tk.W)
        self.sg_order = ttk.Entry(preprocess_frame, width=10)
        self.sg_order.insert(0, "3")
        self.sg_order.grid(row=1, column=1, padx=5)
        
        ttk.Button(preprocess_frame, text="Apply Smoothing", command=self.apply_smoothing).grid(row=2, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        
        # Baseline correction parameters
        ttk.Label(preprocess_frame, text="Lambda:").grid(row=3, column=0, sticky=tk.W)
        self.lambda_param = ttk.Entry(preprocess_frame, width=10)
        self.lambda_param.insert(0, "1e6")
        self.lambda_param.grid(row=3, column=1, padx=5)
        
        ttk.Label(preprocess_frame, text="p-value:").grid(row=4, column=0, sticky=tk.W)
        self.p_param = ttk.Entry(preprocess_frame, width=10)
        self.p_param.insert(0, "0.01")
        self.p_param.grid(row=4, column=1, padx=5)
        
        ttk.Button(preprocess_frame, text="Baseline Correction", command=self.baseline_correction).grid(row=5, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        
        # Analysis section
        analysis_frame = ttk.LabelFrame(control_frame, text="Analysis", padding="10")
        analysis_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(analysis_frame, text="Peak Height:").grid(row=0, column=0, sticky=tk.W)
        self.peak_height = ttk.Entry(analysis_frame, width=10)
        self.peak_height.insert(0, "0.1")
        self.peak_height.grid(row=0, column=1, padx=5)
        
        ttk.Button(analysis_frame, text="Identify Peaks", command=self.identify_peaks).grid(row=1, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(analysis_frame, text="Deconvolution", command=self.deconvolution).grid(row=2, column=0, columnspan=2, pady=5, sticky=(tk.W, tk.E))
        
        # Fitting section
        fitting_frame = ttk.LabelFrame(control_frame, text="Peak Fitting", padding="10")
        fitting_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Button(fitting_frame, text="Gaussian Fit", command=lambda: self.fit_peaks('gaussian')).grid(row=0, column=0, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(fitting_frame, text="Lorentzian Fit", command=lambda: self.fit_peaks('lorentzian')).grid(row=1, column=0, pady=5, sticky=(tk.W, tk.E))
        ttk.Button(fitting_frame, text="Voigt Fit", command=lambda: self.fit_peaks('voigt')).grid(row=2, column=0, pady=5, sticky=(tk.W, tk.E))
        
        # Reset button
        ttk.Button(control_frame, text="Reset to Original", command=self.reset_data).grid(row=4, column=0, pady=10, sticky=(tk.W, tk.E))
        
        # Right panel - Plot
        plot_frame = ttk.LabelFrame(main_frame, text="Spectrum", padding="10")
        plot_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # Create matplotlib figure
        self.fig = Figure(figsize=(10, 7), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.ax.set_xlabel('Wavenumber (cm⁻¹)', fontsize=12)
        self.ax.set_ylabel('Intensity (a.u.)', fontsize=12)
        self.ax.set_title('Raman Spectrum', fontsize=14, fontweight='bold')
        self.ax.grid(True, alpha=0.3)
        
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def import_csv(self):
        """Import Raman spectrum data from CSV file"""
        filename = filedialog.askopenfilename(
            title="Select CSV file",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                data = pd.read_csv(filename)
                
                # Assume first column is wavenumber, second is intensity
                if data.shape[1] >= 2:
                    self.wavenumber = data.iloc[:, 0].values
                    self.intensity = data.iloc[:, 1].values
                    self.processed_intensity = self.intensity.copy()
                    self.baseline = None
                    self.peaks = None
                    self.fitted_curves = []
                    
                    self.plot_spectrum()
                    messagebox.showinfo("Success", "Data imported successfully!")
                else:
                    messagebox.showerror("Error", "CSV must have at least 2 columns (wavenumber, intensity)")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to import CSV: {str(e)}")
    
    def apply_smoothing(self):
        """Apply Savitzky-Golay smoothing filter"""
        if self.intensity is None:
            messagebox.showwarning("Warning", "Please import data first!")
            return
        
        try:
            window = int(self.sg_window.get())
            order = int(self.sg_order.get())
            
            if window % 2 == 0:
                window += 1  # Must be odd
            
            if window < order + 2:
                messagebox.showerror("Error", "Window size must be larger than polynomial order")
                return
            
            if window > len(self.intensity):
                window = len(self.intensity) if len(self.intensity) % 2 == 1 else len(self.intensity) - 1
            
            # Apply smoothing to the current processed intensity (which could be raw or already baseline corrected)
            self.processed_intensity = savgol_filter(self.processed_intensity, window, order)
            self.plot_spectrum()
            messagebox.showinfo("Success", "Smoothing applied successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Smoothing failed: {str(e)}")
    
    def baseline_correction(self):
        """Apply Asymmetric Least Squares baseline correction"""
        if self.processed_intensity is None:
            messagebox.showwarning("Warning", "Please import data first!")
            return
        
        try:
            lam = float(self.lambda_param.get())
            p = float(self.p_param.get())
            
            self.baseline = self.als_baseline(self.processed_intensity, lam, p)
            self.processed_intensity = self.processed_intensity - self.baseline
            
            self.plot_spectrum()
            messagebox.showinfo("Success", "Baseline correction applied successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Baseline correction failed: {str(e)}")
    
    def als_baseline(self, y, lam, p, niter=10):
        """Asymmetric Least Squares baseline correction algorithm"""
        L = len(y)
        D = diags([1, -2, 1], [0, -1, -2], shape=(L, L-2))
        D = lam * D.dot(D.transpose())
        w = np.ones(L)
        W = diags(w, 0, shape=(L, L))
        
        for i in range(niter):
            W.setdiag(w)
            Z = W + D
            z = spsolve(Z, w*y)
            w = p * (y > z) + (1-p) * (y < z)
        
        return z
    
    def identify_peaks(self):
        """Identify peaks in the spectrum"""
        if self.processed_intensity is None:
            messagebox.showwarning("Warning", "Please import data first!")
            return
        
        try:
            height = float(self.peak_height.get())
            max_intensity = np.max(self.processed_intensity)
            
            self.peaks, properties = find_peaks(
                self.processed_intensity,
                height=height * max_intensity,
                prominence=0.05 * max_intensity
            )
            
            self.plot_spectrum()
            messagebox.showinfo("Success", f"Found {len(self.peaks)} peaks!")
        except Exception as e:
            messagebox.showerror("Error", f"Peak identification failed: {str(e)}")
    
    def deconvolution(self):
        """Perform spectral deconvolution"""
        if self.peaks is None or len(self.peaks) == 0:
            messagebox.showwarning("Warning", "Please identify peaks first!")
            return
        
        try:
            # Fit multiple Gaussian peaks
            self.fitted_curves = []
            
            for peak_idx in self.peaks:
                # Define region around peak
                width = 50
                start = max(0, peak_idx - width)
                end = min(len(self.wavenumber), peak_idx + width)
                
                x_region = self.wavenumber[start:end]
                y_region = self.processed_intensity[start:end]
                
                # Initial parameters: amplitude, center, width
                p0 = [y_region.max(), self.wavenumber[peak_idx], 10]
                
                try:
                    popt, _ = curve_fit(self.gaussian, x_region, y_region, p0=p0, maxfev=5000)
                    
                    # Generate fitted curve
                    fitted_y = self.gaussian(self.wavenumber, *popt)
                    self.fitted_curves.append((popt, fitted_y))
                except:
                    continue
            
            self.plot_spectrum()
            messagebox.showinfo("Success", f"Deconvolution completed with {len(self.fitted_curves)} components!")
        except Exception as e:
            messagebox.showerror("Error", f"Deconvolution failed: {str(e)}")
    
    def fit_peaks(self, fit_type):
        """Fit peaks with specified function type"""
        if self.peaks is None or len(self.peaks) == 0:
            messagebox.showwarning("Warning", "Please identify peaks first!")
            return
        
        try:
            self.fitted_curves = []
            
            for peak_idx in self.peaks:
                width = 50
                start = max(0, peak_idx - width)
                end = min(len(self.wavenumber), peak_idx + width)
                
                x_region = self.wavenumber[start:end]
                y_region = self.processed_intensity[start:end]
                
                if fit_type == 'gaussian':
                    p0 = [y_region.max(), self.wavenumber[peak_idx], 10]
                    func = self.gaussian
                elif fit_type == 'lorentzian':
                    p0 = [y_region.max(), self.wavenumber[peak_idx], 10]
                    func = self.lorentzian
                elif fit_type == 'voigt':
                    p0 = [y_region.max(), self.wavenumber[peak_idx], 10, 10]
                    func = self.voigt
                
                try:
                    popt, _ = curve_fit(func, x_region, y_region, p0=p0, maxfev=5000)
                    fitted_y = func(self.wavenumber, *popt)
                    self.fitted_curves.append((popt, fitted_y))
                except:
                    continue
            
            self.plot_spectrum()
            messagebox.showinfo("Success", f"{fit_type.capitalize()} fitting completed!")
        except Exception as e:
            messagebox.showerror("Error", f"Fitting failed: {str(e)}")
    
    @staticmethod
    def gaussian(x, amp, cen, wid):
        """Gaussian function"""
        return amp * np.exp(-(x - cen)**2 / (2 * wid**2))
    
    @staticmethod
    def lorentzian(x, amp, cen, wid):
        """Lorentzian function"""
        return amp * wid**2 / ((x - cen)**2 + wid**2)
    
    @staticmethod
    def voigt(x, amp, cen, sigma, gamma):
        """Voigt profile (approximation)"""
        from scipy.special import wofz
        z = ((x - cen) + 1j*gamma) / (sigma * np.sqrt(2))
        return amp * np.real(wofz(z)) / (sigma * np.sqrt(2*np.pi))
    
    def plot_spectrum(self):
        """Plot the spectrum with all overlays"""
        self.ax.clear()
        
        if self.wavenumber is not None and self.intensity is not None:
            # Plot original spectrum (faint)
            self.ax.plot(self.wavenumber, self.intensity, 'gray', alpha=0.3, label='Original', linewidth=1)
            
            # Plot processed spectrum
            self.ax.plot(self.wavenumber, self.processed_intensity, 'b-', label='Processed', linewidth=2)
            
            # Plot baseline if exists
            if self.baseline is not None:
                self.ax.plot(self.wavenumber, self.baseline, 'g--', label='Baseline', linewidth=1.5)
            
            # Plot identified peaks
            if self.peaks is not None and len(self.peaks) > 0:
                self.ax.plot(self.wavenumber[self.peaks], self.processed_intensity[self.peaks], 
                           'ro', markersize=8, label='Peaks')
                
                # Annotate peaks
                for peak in self.peaks:
                    self.ax.annotate(f'{self.wavenumber[peak]:.1f}',
                                   xy=(self.wavenumber[peak], self.processed_intensity[peak]),
                                   xytext=(0, 10), textcoords='offset points',
                                   ha='center', fontsize=8,
                                   bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.7))
            
            # Plot fitted curves
            if self.fitted_curves:
                for i, (params, fitted_y) in enumerate(self.fitted_curves):
                    self.ax.plot(self.wavenumber, fitted_y, '--', linewidth=1.5, 
                               label=f'Fit {i+1}', alpha=0.7)
            
            self.ax.set_xlabel('Wavenumber (cm⁻¹)', fontsize=12)
            self.ax.set_ylabel('Intensity (a.u.)', fontsize=12)
            self.ax.set_title('Raman Spectrum', fontsize=14, fontweight='bold')
            self.ax.legend(loc='best', fontsize=9)
            self.ax.grid(True, alpha=0.3)
        
        self.canvas.draw()
    
    def reset_data(self):
        """Reset to original data"""
        if self.intensity is not None:
            self.processed_intensity = self.intensity.copy()
            self.baseline = None
            self.peaks = None
            self.fitted_curves = []
            self.plot_spectrum()
            messagebox.showinfo("Success", "Data reset to original!")
        else:
            messagebox.showwarning("Warning", "No data to reset!")
    
    def export_spectrum_png(self):
        """Export spectrum as PNG"""
        if self.wavenumber is None:
            messagebox.showwarning("Warning", "No data to export!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG files", "*.png"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.fig.savefig(filename, dpi=300, bbox_inches='tight')
                messagebox.showinfo("Success", f"Spectrum saved as {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {str(e)}")
    
    def export_spectrum_jpeg(self):
        """Export spectrum as JPEG"""
        if self.wavenumber is None:
            messagebox.showwarning("Warning", "No data to export!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".jpg",
            filetypes=[("JPEG files", "*.jpg"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                self.fig.savefig(filename, dpi=300, bbox_inches='tight', format='jpg')
                messagebox.showinfo("Success", f"Spectrum saved as {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {str(e)}")
    
    def export_data_csv(self):
        """Export analyzed data as CSV"""
        if self.wavenumber is None:
            messagebox.showwarning("Warning", "No data to export!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                # Prepare data dictionary
                data_dict = {
                    'Wavenumber': self.wavenumber,
                    'Original_Intensity': self.intensity,
                    'Processed_Intensity': self.processed_intensity
                }
                
                if self.baseline is not None:
                    data_dict['Baseline'] = self.baseline
                
                # Create DataFrame
                df = pd.DataFrame(data_dict)
                
                # Add peak information
                if self.peaks is not None and len(self.peaks) > 0:
                    peak_data = pd.DataFrame({
                        'Peak_Wavenumber': self.wavenumber[self.peaks],
                        'Peak_Intensity': self.processed_intensity[self.peaks]
                    })
                    
                    # Save main data
                    df.to_csv(filename, index=False)
                    
                    # Save peak data in separate section
                    with open(filename, 'a') as f:
                        f.write('\n\nIdentified Peaks\n')
                        peak_data.to_csv(f, index=False)
                else:
                    df.to_csv(filename, index=False)
                
                messagebox.showinfo("Success", f"Data saved as {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {str(e)}")


def main():
    root = tk.Tk()
    app = RamanAnalyzerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()