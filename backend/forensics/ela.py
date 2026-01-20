"""
Error Level Analysis (ELA) Engine

ELA detects image manipulation by analyzing JPEG compression artifacts.
When an image is modified, the edited regions often have different
compression error levels than the original content.
"""

import cv2
import numpy as np
from PIL import Image
import io


def perform_ela(image_bytes: bytes, quality: int = 90, scale: int = 15) -> tuple[np.ndarray, np.ndarray]:
    """
    Perform Error Level Analysis on an image.
    
    How it works:
    1. Load the original image
    2. Re-compress it as JPEG at specified quality
    3. Calculate the absolute difference between original and re-compressed
    4. Enhance the difference to make discrepancies visible
    
    Args:
        image_bytes: Raw image bytes
        quality: JPEG compression quality (lower = more compression artifacts)
        scale: Brightness enhancement multiplier
    
    Returns:
        Tuple of (original_image, ela_image) as numpy arrays (BGR format)
    """
    # Load original image
    nparr = np.frombuffer(image_bytes, np.uint8)
    original = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if original is None:
        raise ValueError("Could not decode image")
    
    # Convert to PIL for JPEG compression
    original_rgb = cv2.cvtColor(original, cv2.COLOR_BGR2RGB)
    pil_image = Image.fromarray(original_rgb)
    
    # Re-compress as JPEG
    buffer = io.BytesIO()
    pil_image.save(buffer, format='JPEG', quality=quality)
    buffer.seek(0)
    
    # Load re-compressed image
    recompressed_pil = Image.open(buffer)
    recompressed = cv2.cvtColor(np.array(recompressed_pil), cv2.COLOR_RGB2BGR)
    
    # Calculate absolute difference
    ela = cv2.absdiff(original, recompressed)
    
    # Enhance the difference (scale up brightness)
    ela = cv2.convertScaleAbs(ela, alpha=scale, beta=0)
    
    return original, ela


def generate_heatmap(ela_image: np.ndarray, colormap: int = cv2.COLORMAP_JET) -> np.ndarray:
    """
    Convert ELA grayscale output to a color heatmap.
    
    Higher values (potential tampering) appear as hot colors (red/yellow).
    Lower values (authentic regions) appear as cool colors (blue/green).
    
    Args:
        ela_image: ELA difference image (BGR)
        colormap: OpenCV colormap to apply
    
    Returns:
        Color heatmap as numpy array (BGR format)
    """
    # Convert to grayscale for heatmap
    gray = cv2.cvtColor(ela_image, cv2.COLOR_BGR2GRAY)
    
    # Apply colormap
    heatmap = cv2.applyColorMap(gray, colormap)
    
    return heatmap


def calculate_ela_score(ela_image: np.ndarray) -> dict:
    """
    Calculate statistical metrics from ELA image to determine tampering probability.
    
    Args:
        ela_image: ELA difference image
    
    Returns:
        Dictionary with score metrics
    """
    # Convert to grayscale
    gray = cv2.cvtColor(ela_image, cv2.COLOR_BGR2GRAY)
    
    # Calculate statistics
    mean_val = float(np.mean(gray))
    std_val = float(np.std(gray))
    max_val = float(np.max(gray))
    
    # Calculate percentage of high-intensity pixels (potential tampering)
    threshold = 100  # Pixels above this are suspicious
    high_intensity_pixels = np.sum(gray > threshold)
    total_pixels = gray.size
    suspicious_ratio = (high_intensity_pixels / total_pixels) * 100
    
    # Calculate overall tampering score (0-100)
    # Based on mean intensity, standard deviation, and suspicious regions
    tampering_score = min(100, (mean_val * 0.3 + std_val * 0.4 + suspicious_ratio * 3))
    
    # Determine verdict
    if tampering_score > 60:
        verdict = "HIGH PROBABILITY OF TAMPERING"
        confidence = "high"
    elif tampering_score > 30:
        verdict = "POSSIBLE TAMPERING DETECTED"
        confidence = "medium"
    else:
        verdict = "IMAGE APPEARS AUTHENTIC"
        confidence = "low"
    
    return {
        "tampering_score": round(tampering_score, 2),
        "mean_error": round(mean_val, 2),
        "std_deviation": round(std_val, 2),
        "max_error": round(max_val, 2),
        "suspicious_percentage": round(suspicious_ratio, 2),
        "verdict": verdict,
        "confidence": confidence
    }


def overlay_heatmap(original: np.ndarray, heatmap: np.ndarray, alpha: float = 0.5) -> np.ndarray:
    """
    Overlay heatmap on original image for better visualization.
    
    Args:
        original: Original image
        heatmap: ELA heatmap
        alpha: Blend factor (0 = only original, 1 = only heatmap)
    
    Returns:
        Blended image
    """
    # Ensure same size
    if original.shape != heatmap.shape:
        heatmap = cv2.resize(heatmap, (original.shape[1], original.shape[0]))
    
    # Blend images
    overlay = cv2.addWeighted(original, 1 - alpha, heatmap, alpha, 0)
    
    return overlay
