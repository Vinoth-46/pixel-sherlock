"""
AI-Generated Image Detection using Frequency Analysis

AI generators (GANs, Diffusion Models) leave unique fingerprints in the
frequency domain that are invisible to the human eye but detectable via FFT.

Key Detection Methods:
1. FFT Spectrum Analysis - AI images often have unusual frequency patterns
2. Noise Pattern Analysis - Synthetic images have distinct noise characteristics
3. Texture Consistency - AI tends to create unnaturally uniform textures
"""

import cv2
import numpy as np
from scipy import fftpack
from typing import Tuple


def compute_fft_spectrum(image: np.ndarray) -> np.ndarray:
    """
    Compute the 2D FFT magnitude spectrum of an image.
    
    AI-generated images often show distinct patterns in the frequency domain:
    - GANs may show checkerboard artifacts
    - Diffusion models may show unusual high-frequency components
    
    Args:
        image: Input image (BGR format)
    
    Returns:
        Magnitude spectrum (log-scaled for visualization)
    """
    # Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    # Compute 2D FFT
    f_transform = np.fft.fft2(gray.astype(np.float32))
    f_shift = np.fft.fftshift(f_transform)
    
    # Compute magnitude spectrum (log scale for better visualization)
    magnitude = np.abs(f_shift)
    magnitude = np.log1p(magnitude)
    
    # Normalize to 0-255 for display
    magnitude = cv2.normalize(magnitude, None, 0, 255, cv2.NORM_MINMAX)
    
    return magnitude.astype(np.uint8)


def analyze_frequency_patterns(image: np.ndarray) -> dict:
    """
    Analyze frequency domain for AI-generation artifacts.
    
    Detection heuristics:
    1. High-frequency ratio - AI images often have unusual HF content
    2. Radial symmetry - Natural images have different symmetry than AI
    3. Peak detection - GAN artifacts create specific frequency peaks
    
    Args:
        image: Input image (BGR format)
    
    Returns:
        Dictionary with analysis metrics
    """
    # Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Compute FFT
    f_transform = np.fft.fft2(gray.astype(np.float32))
    f_shift = np.fft.fftshift(f_transform)
    magnitude = np.abs(f_shift)
    
    # Get image dimensions
    rows, cols = gray.shape
    center_row, center_col = rows // 2, cols // 2
    
    # Create radial distance map from center
    y, x = np.ogrid[:rows, :cols]
    r = np.sqrt((x - center_col)**2 + (y - center_row)**2)
    
    # Define frequency bands (low, mid, high)
    max_r = np.sqrt(center_row**2 + center_col**2)
    low_mask = r < (max_r * 0.1)
    mid_mask = (r >= max_r * 0.1) & (r < max_r * 0.4)
    high_mask = r >= max_r * 0.4
    
    # Calculate energy in each band
    total_energy = np.sum(magnitude)
    low_energy = np.sum(magnitude[low_mask]) / total_energy if total_energy > 0 else 0
    mid_energy = np.sum(magnitude[mid_mask]) / total_energy if total_energy > 0 else 0
    high_energy = np.sum(magnitude[high_mask]) / total_energy if total_energy > 0 else 0
    
    # AI Detection heuristics
    # 1. Unusual high-frequency ratio (AI often has more uniform HF distribution)
    hf_ratio = high_energy / (low_energy + 1e-10)
    
    # 2. Calculate spectral entropy (AI images tend to have lower entropy)
    normalized_mag = magnitude / (total_energy + 1e-10)
    normalized_mag = normalized_mag[normalized_mag > 0]
    spectral_entropy = -np.sum(normalized_mag * np.log2(normalized_mag + 1e-10))
    
    # 3. Detect periodic artifacts (checkerboard patterns from GANs)
    # Look for unusual peaks in the spectrum
    mean_mag = np.mean(magnitude)
    std_mag = np.std(magnitude)
    peaks = np.sum(magnitude > (mean_mag + 3 * std_mag))
    peak_ratio = peaks / magnitude.size
    
    # 4. Radial variance analysis
    # AI images often have more uniform radial distribution
    radial_bins = 20
    radial_means = []
    for i in range(radial_bins):
        r_min = i * max_r / radial_bins
        r_max = (i + 1) * max_r / radial_bins
        ring_mask = (r >= r_min) & (r < r_max)
        if np.any(ring_mask):
            radial_means.append(np.mean(magnitude[ring_mask]))
    
    radial_variance = float(np.var(radial_means)) if radial_means else 0.0
    
    return {
        "low_freq_energy": float(round(low_energy * 100, 2)),
        "mid_freq_energy": float(round(mid_energy * 100, 2)),
        "high_freq_energy": float(round(high_energy * 100, 2)),
        "hf_ratio": float(round(hf_ratio, 4)),
        "spectral_entropy": float(round(spectral_entropy, 2)),
        "peak_ratio": float(round(peak_ratio * 100, 4)),
        "radial_variance": float(round(radial_variance, 2))
    }


def analyze_noise_patterns(image: np.ndarray) -> dict:
    """
    Analyze noise characteristics to detect AI generation.
    
    AI-generated images often have:
    1. Unnaturally uniform noise distribution
    2. Missing camera sensor noise patterns
    3. Consistent noise across all regions
    
    Args:
        image: Input image (BGR format)
    
    Returns:
        Dictionary with noise analysis metrics
    """
    # Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Extract noise using high-pass filter
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    noise = cv2.absdiff(gray, blur)
    
    # Noise statistics
    noise_mean = float(np.mean(noise))
    noise_std = float(np.std(noise))
    noise_max = float(np.max(noise))
    
    # Divide image into blocks and analyze noise consistency
    block_size = 64
    rows, cols = gray.shape
    block_stds = []
    
    for i in range(0, rows - block_size, block_size):
        for j in range(0, cols - block_size, block_size):
            block = noise[i:i+block_size, j:j+block_size]
            block_stds.append(np.std(block))
    
    # AI images tend to have very consistent noise across blocks
    noise_consistency = float(np.std(block_stds)) if block_stds else 0.0
    
    # Calculate local binary pattern variance (texture uniformity)
    # AI images often have unnaturally uniform textures
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    texture_variance = float(laplacian.var())
    
    return {
        "noise_mean": float(round(noise_mean, 2)),
        "noise_std": float(round(noise_std, 2)),
        "noise_consistency": float(round(noise_consistency, 4)),
        "texture_variance": float(round(texture_variance, 2))
    }


def detect_ai_generation(image: np.ndarray) -> dict:
    """
    Main AI detection function combining multiple analysis methods.
    
    Args:
        image: Input image (BGR format)
    
    Returns:
        Dictionary with AI detection results
    """
    # Run frequency analysis
    freq_analysis = analyze_frequency_patterns(image)
    
    # Run noise analysis
    noise_analysis = analyze_noise_patterns(image)
    
    # Compute FFT visualization
    fft_spectrum = compute_fft_spectrum(image)
    
    # Additional analysis for color patterns
    if len(image.shape) == 3:
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        
        # Color saturation analysis - AI art often has very saturated colors
        saturation_mean = float(np.mean(s))
        saturation_std = float(np.std(s))
        
        # Gradient smoothness - AI creates unnaturally smooth gradients
        gradient_x = cv2.Sobel(v, cv2.CV_64F, 1, 0, ksize=3)
        gradient_y = cv2.Sobel(v, cv2.CV_64F, 0, 1, ksize=3)
        gradient_mag = np.sqrt(gradient_x**2 + gradient_y**2)
        gradient_uniformity = float(np.std(gradient_mag))
    else:
        saturation_mean = 0
        saturation_std = 0
        gradient_uniformity = float(np.std(cv2.Sobel(image, cv2.CV_64F, 1, 0, ksize=3)))
    
    # Calculate AI probability score based on multiple factors
    ai_score = 0
    ai_indicators = []
    
    # Heuristic 1: Unusual high-frequency ratio
    if freq_analysis["hf_ratio"] < 0.3:
        ai_score += 15
        ai_indicators.append("Low high-frequency content")
    elif freq_analysis["hf_ratio"] > 1.2:
        ai_score += 15
        ai_indicators.append("Unusual high-frequency distribution")
    
    # Heuristic 2: Low spectral entropy (too uniform)
    if freq_analysis["spectral_entropy"] < 8:
        ai_score += 20
        ai_indicators.append("Low spectral entropy (uniform frequency distribution)")
    
    # Heuristic 3: Unusual peak ratio (GAN checkerboard)
    if freq_analysis["peak_ratio"] > 0.05:
        ai_score += 15
        ai_indicators.append("Unusual frequency peaks detected")
    
    # Heuristic 4: Very consistent noise (synthetic)
    if noise_analysis["noise_consistency"] < 1.5:
        ai_score += 15
        ai_indicators.append("Unnaturally uniform noise pattern")
    
    # Heuristic 5: Low texture variance
    if noise_analysis["texture_variance"] < 150:
        ai_score += 10
        ai_indicators.append("Low texture variance (synthetic smoothness)")
    
    # Heuristic 6: High color saturation (AI art tends to be very colorful)
    if saturation_mean > 80:
        ai_score += 15
        ai_indicators.append("Unusually high color saturation")
    
    # Heuristic 7: Smooth gradients (AI creates perfect gradients)
    if gradient_uniformity < 30:
        ai_score += 15
        ai_indicators.append("Unnaturally smooth gradient transitions")
    
    # Heuristic 8: Low radial variance (uniform frequency distribution)
    if freq_analysis["radial_variance"] < 1000:
        ai_score += 10
        ai_indicators.append("Uniform radial frequency distribution")
    
    # Cap at 100
    ai_score = min(100, ai_score)
    
    # Determine verdict
    if ai_score >= 50:
        verdict = "LIKELY AI-GENERATED"
        confidence = "high"
    elif ai_score >= 30:
        verdict = "POSSIBLY AI-GENERATED"
        confidence = "medium"
    else:
        verdict = "LIKELY AUTHENTIC PHOTOGRAPH"
        confidence = "low"
    
    return {
        "ai_score": float(round(ai_score, 2)),
        "verdict": verdict,
        "confidence": confidence,
        "indicators": ai_indicators,
        "frequency_analysis": freq_analysis,
        "noise_analysis": noise_analysis,
        "fft_spectrum": fft_spectrum
    }


def generate_ai_heatmap(image: np.ndarray) -> np.ndarray:
    """
    Generate a heatmap highlighting regions that appear AI-generated.
    
    Uses local frequency analysis to identify synthetic-looking regions.
    
    Args:
        image: Input image (BGR format)
    
    Returns:
        Heatmap image (BGR format)
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    rows, cols = gray.shape
    block_size = 32
    heatmap = np.zeros((rows, cols), dtype=np.float32)
    
    # Analyze each block
    for i in range(0, rows - block_size, block_size // 2):
        for j in range(0, cols - block_size, block_size // 2):
            block = gray[i:i+block_size, j:j+block_size]
            
            # Compute local FFT
            f_transform = np.fft.fft2(block.astype(np.float32))
            magnitude = np.abs(f_transform)
            
            # Calculate local entropy (low = synthetic)
            normalized = magnitude / (np.sum(magnitude) + 1e-10)
            normalized = normalized[normalized > 0]
            entropy = -np.sum(normalized * np.log2(normalized + 1e-10))
            
            # Also check noise consistency
            blur = cv2.GaussianBlur(block, (3, 3), 0)
            noise = cv2.absdiff(block, blur)
            noise_var = np.var(noise)
            
            # Combine metrics (lower entropy + lower noise variance = more synthetic)
            synthetic_score = (1 / (entropy + 1)) * 100 + (1 / (noise_var + 1)) * 50
            
            # Apply to heatmap
            heatmap[i:i+block_size, j:j+block_size] = np.maximum(
                heatmap[i:i+block_size, j:j+block_size],
                synthetic_score
            )
    
    # Normalize and apply colormap
    heatmap = cv2.normalize(heatmap, None, 0, 255, cv2.NORM_MINMAX)
    heatmap = heatmap.astype(np.uint8)
    heatmap_color = cv2.applyColorMap(heatmap, cv2.COLORMAP_PLASMA)
    
    return heatmap_color
