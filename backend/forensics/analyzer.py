"""
Forensic Analyzer - Main analysis orchestrator
Combines multiple forensic techniques for comprehensive image analysis
"""

import cv2
import numpy as np
import base64
from dataclasses import dataclass
from typing import Optional

from .ela import perform_ela, generate_heatmap, calculate_ela_score, overlay_heatmap
from .ai_detection import detect_ai_generation, generate_ai_heatmap


@dataclass
class AnalysisResult:
    """Container for forensic analysis results"""
    original_b64: str
    ela_b64: str
    heatmap_b64: str
    overlay_b64: str
    scores: dict
    metadata: dict


def numpy_to_base64(image: np.ndarray) -> str:
    """Convert numpy image array to base64 string for JSON transfer"""
    _, buffer = cv2.imencode('.png', image)
    return base64.b64encode(buffer).decode('utf-8')


class ForensicAnalyzer:
    """
    Main forensic analysis class.
    Orchestrates various detection techniques and produces comprehensive results.
    """
    
    def __init__(self, ela_quality: int = 90, ela_scale: int = 15):
        """
        Initialize analyzer with configuration.
        
        Args:
            ela_quality: JPEG quality for ELA (lower = more sensitive)
            ela_scale: Brightness enhancement factor
        """
        self.ela_quality = ela_quality
        self.ela_scale = ela_scale
    
    def analyze(self, image_bytes: bytes, filename: str = "unknown") -> dict:
        """
        Perform complete forensic analysis on an image.
        
        Args:
            image_bytes: Raw image file bytes
            filename: Original filename for metadata
        
        Returns:
            Dictionary containing all analysis results
        """
        # Load original image
        nparr = np.frombuffer(image_bytes, np.uint8)
        original = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if original is None:
            raise ValueError("Could not decode image")
        
        # Validate image for edge cases
        warnings = []
        gray = cv2.cvtColor(original, cv2.COLOR_BGR2GRAY)
        image_std = float(np.std(gray))
        
        # Check for solid color or nearly uniform images
        if image_std < 5:
            warnings.append("Image appears to be a solid color or nearly uniform. Analysis may be unreliable.")
        elif image_std < 20:
            warnings.append("Image has very low variation. Results should be interpreted with caution.")
        
        # Check for very small images
        if original.shape[0] < 100 or original.shape[1] < 100:
            warnings.append("Image is very small. Analysis accuracy may be reduced.")
        
        # Perform ELA
        _, ela = perform_ela(
            image_bytes, 
            quality=self.ela_quality, 
            scale=self.ela_scale
        )
        
        # Generate ELA visualizations
        ela_heatmap = generate_heatmap(ela)
        ela_overlay = overlay_heatmap(original, ela_heatmap, alpha=0.4)
        
        # Calculate ELA scores
        ela_scores = calculate_ela_score(ela)
        
        # Perform AI detection
        ai_result = detect_ai_generation(original)
        ai_heatmap = generate_ai_heatmap(original)
        
        # Get image metadata
        metadata = {
            "filename": filename,
            "dimensions": f"{original.shape[1]}x{original.shape[0]}",
            "channels": original.shape[2] if len(original.shape) > 2 else 1,
            "file_size_kb": round(len(image_bytes) / 1024, 2),
            "ela_quality": self.ela_quality,
            "ela_scale": self.ela_scale,
            "image_std_dev": round(image_std, 2)
        }
        
        # Convert images to base64 for JSON response
        result = {
            "original": numpy_to_base64(original),
            "ela": numpy_to_base64(ela),
            "heatmap": numpy_to_base64(ela_heatmap),
            "overlay": numpy_to_base64(ela_overlay),
            "scores": ela_scores,
            "metadata": metadata,
            "warnings": warnings,  # Edge case warnings
            # AI Detection results
            "ai_detection": {
                "ai_score": ai_result["ai_score"],
                "verdict": ai_result["verdict"],
                "confidence": ai_result["confidence"],
                "indicators": ai_result["indicators"],
                "frequency_analysis": ai_result["frequency_analysis"],
                "noise_analysis": ai_result["noise_analysis"]
            },
            "fft_spectrum": numpy_to_base64(ai_result["fft_spectrum"]),
            "ai_heatmap": numpy_to_base64(ai_heatmap)
        }
        
        return result
    
    def quick_scan(self, image_bytes: bytes) -> dict:
        """
        Perform a quick scan returning only the score and verdict.
        Useful for batch processing or API endpoints.
        
        Args:
            image_bytes: Raw image file bytes
        
        Returns:
            Dictionary with scores only (no images)
        """
        # Load image
        nparr = np.frombuffer(image_bytes, np.uint8)
        original = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        _, ela = perform_ela(
            image_bytes,
            quality=self.ela_quality,
            scale=self.ela_scale
        )
        
        ela_scores = calculate_ela_score(ela)
        ai_result = detect_ai_generation(original)
        
        return {
            "ela": ela_scores,
            "ai": {
                "ai_score": ai_result["ai_score"],
                "verdict": ai_result["verdict"],
                "confidence": ai_result["confidence"],
                "indicators": ai_result["indicators"]
            }
        }

