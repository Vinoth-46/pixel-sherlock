"""
Pixel-Sherlock Forensics Engine
Image tampering detection using Error Level Analysis
AI-generated image detection using frequency analysis
"""

from .ela import perform_ela, generate_heatmap
from .ai_detection import detect_ai_generation, generate_ai_heatmap
from .analyzer import ForensicAnalyzer

__all__ = ['perform_ela', 'generate_heatmap', 'detect_ai_generation', 'generate_ai_heatmap', 'ForensicAnalyzer']
