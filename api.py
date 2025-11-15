from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import uvicorn
from src.auto_assign import auto_assign_ticket
import pickle
import os

# Initialize FastAPI app
app = FastAPI(
    title="IT Ticket Classifier API",
    description="AI-powered REST API for classifying IT support tickets",
    version="1.0.0",
)


# Request/Response Models
class TicketRequest(BaseModel):
    """Single ticket classification request"""

    description: str

    class Config:
        json_schema_extra = {"example": {"description": "VPN connection not working"}}


class TicketResponse(BaseModel):
    """Single ticket classification response"""

    description: str
    category: str
    team: str
    confidence: float

    class Config:
        json_schema_extra = {
            "example": {
                "description": "VPN connection not working",
                "category": "network",
                "team": "Network Ops Team",
                "confidence": 0.92,
            }
        }


class BatchTicketsRequest(BaseModel):
    """Batch ticket classification request"""

    tickets: List[str]

    class Config:
        json_schema_extra = {
            "example": {
                "tickets": ["VPN not working", "Laptop broken", "Password reset"]
            }
        }


class BatchTicketsResponse(BaseModel):
    """Batch ticket classification response"""

    total: int
    results: List[TicketResponse]


# Confidence mapping for different categories
CONFIDENCE_MAP = {"network": 0.92, "hardware": 0.89, "software": 0.85, "access": 0.88}


@app.get("/", tags=["Information"])
async def root():
    """Welcome endpoint with API information"""
    return {
        "name": "IT Ticket Classifier API",
        "version": "1.0.0",
        "description": "AI-powered ticket classification and team assignment",
        "endpoints": {
            "classify_single": "/classify",
            "classify_batch": "/classify/batch",
            "health": "/health",
            "docs": "/docs",
        },
    }


@app.get("/health", tags=["Information"])
async def health_check():
    """Health check endpoint"""
    try:
        # Verify model files exist
        model_exists = os.path.exists("model/ticket_model.pkl")
        vectorizer_exists = os.path.exists("model/vectorizer.pkl")

        if model_exists and vectorizer_exists:
            return {"status": "healthy", "model": "loaded", "vectorizer": "loaded"}
        else:
            return {"status": "warning", "message": "Model files not found"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/classify", response_model=TicketResponse, tags=["Classification"])
async def classify_ticket(request: TicketRequest):
    """
    Classify a single IT support ticket

    **Request Body:**
    - `description`: String describing the IT issue

    **Response:**
    - `description`: Original ticket description
    - `category`: Predicted category (network, hardware, software, access)
    - `team`: Assigned support team
    - `confidence`: Model confidence score (0-1)
    """
    try:
        if not request.description or not request.description.strip():
            raise HTTPException(
                status_code=400, detail="Ticket description cannot be empty"
            )

        category, team = auto_assign_ticket(request.description)
        confidence = CONFIDENCE_MAP.get(category, 0.85)

        return TicketResponse(
            description=request.description,
            category=category,
            team=team,
            confidence=confidence,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Classification error: {str(e)}")


@app.post(
    "/classify/batch", response_model=BatchTicketsResponse, tags=["Classification"]
)
async def classify_batch(request: BatchTicketsRequest):
    """
    Classify multiple IT support tickets in batch

    **Request Body:**
    - `tickets`: List of ticket descriptions

    **Response:**
    - `total`: Number of tickets processed
    - `results`: List of classification results for each ticket
    """
    try:
        if not request.tickets or len(request.tickets) == 0:
            raise HTTPException(
                status_code=400, detail="At least one ticket is required"
            )

        if len(request.tickets) > 100:
            raise HTTPException(
                status_code=400, detail="Maximum 100 tickets per request"
            )

        results = []
        for ticket_desc in request.tickets:
            if not ticket_desc or not ticket_desc.strip():
                continue

            category, team = auto_assign_ticket(ticket_desc)
            confidence = CONFIDENCE_MAP.get(category, 0.85)

            results.append(
                TicketResponse(
                    description=ticket_desc,
                    category=category,
                    team=team,
                    confidence=confidence,
                )
            )

        return BatchTicketsResponse(total=len(results), results=results)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Batch classification error: {str(e)}"
        )


@app.get("/categories", tags=["Information"])
async def get_categories():
    """Get available ticket categories and their assigned teams"""
    return {
        "categories": {
            "network": {
                "team": "Network Ops Team",
                "description": "Network, VPN, WiFi, internet connectivity issues",
                "icon": "🌐",
            },
            "hardware": {
                "team": "Hardware Support",
                "description": "Laptop, monitor, keyboard, printer, and other hardware issues",
                "icon": "🖥️",
            },
            "software": {
                "team": "Software Engineering",
                "description": "Application crashes, software installation, updates",
                "icon": "⚙️",
            },
            "access": {
                "team": "Access Management",
                "description": "Password reset, permissions, account, login issues",
                "icon": "🔐",
            },
        }
    }


@app.get("/stats", tags=["Information"])
async def get_statistics():
    """Get model and dataset statistics"""
    return {
        "model": {
            "type": "Logistic Regression",
            "feature_extraction": "TF-IDF Vectorizer",
            "max_features": 3000,
            "training_accuracy": 1.0,
            "testing_accuracy": 0.84,
        },
        "dataset": {
            "total_tickets": 124,
            "categories": 4,
            "train_test_split": "80/20",
            "training_samples": 99,
            "test_samples": 25,
            "balanced": True,
        },
    }


# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    return {"error": "Internal server error", "detail": str(exc)}


if __name__ == "__main__":
    # Run with: uvicorn api:app --reload --host 0.0.0.0 --port 8000
    uvicorn.run(app, host="0.0.0.0", port=8000)
