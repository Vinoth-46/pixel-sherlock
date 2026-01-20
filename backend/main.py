"""
Pixel-Sherlock API Server
FastAPI backend for image forensic analysis
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import traceback

from forensics import ForensicAnalyzer

# Initialize FastAPI app
app = FastAPI(
    title="Pixel-Sherlock API",
    description="Image Forgery & Tampering Detection API",
    version="1.0.0"
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize forensic analyzer
analyzer = ForensicAnalyzer(ela_quality=90, ela_scale=15)


@app.get("/")
async def root():
    """API health check endpoint"""
    return {
        "status": "online",
        "service": "Pixel-Sherlock Forensic API",
        "version": "1.0.0"
    }


@app.post("/analyze")
async def analyze_image(file: UploadFile = File(...)):
    """
    Analyze an uploaded image for tampering.
    
    Performs Error Level Analysis (ELA) and returns:
    - Original image (base64)
    - ELA visualization (base64)
    - Heatmap overlay (base64)
    - Tampering scores and verdict
    """
    # Validate file type
    allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}"
        )
    
    # Read file bytes
    try:
        image_bytes = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error reading file: {str(e)}")
    
    # Check file size (max 10MB)
    if len(image_bytes) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Maximum size: 10MB")
    
    # Perform analysis
    try:
        result = analyzer.analyze(image_bytes, filename=file.filename)
        return JSONResponse(content=result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # Print full traceback for debugging
        print("=" * 50)
        print("ANALYSIS ERROR:")
        traceback.print_exc()
        print("=" * 50)
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/quick-scan")
async def quick_scan(file: UploadFile = File(...)):
    """
    Quick scan returning only scores without images.
    Faster for batch processing or preliminary checks.
    """
    # Validate file type
    allowed_types = ["image/jpeg", "image/jpg", "image/png", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_types)}"
        )
    
    try:
        image_bytes = await file.read()
        result = analyzer.quick_scan(image_bytes)
        return JSONResponse(content=result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")


@app.get("/health")
async def health_check():
    """Detailed health check for monitoring"""
    return {
        "status": "healthy",
        "analyzer": "ready",
        "supported_formats": ["JPEG", "PNG", "WebP"]
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
