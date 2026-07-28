from pydantic import BaseModel
from typing import Dict, Any, List, Optional

class ChatbotContext(BaseModel):
    currentPage: Optional[str] = None
    cartItems: Optional[int] = None
    userSegment: Optional[str] = None
    sessionId: Optional[str] = None
    pageVisitHistory: Optional[List[str]] = None
    cartInteractionAttempts: Optional[int] = None
    
    class Config:
        extra = "allow"

class ChatbotRequest(BaseModel):
    userMessage: str
    context: Optional[ChatbotContext] = None

class ChatbotSuggestionsRequest(BaseModel):
    context: Optional[ChatbotContext] = None

class BehaviorData(BaseModel):
    pageVisitHistory: Optional[List[str]] = None
    cartInteractionAttempts: Optional[int] = None
    checkoutAttempts: Optional[int] = None
    
    class Config:
        extra = "allow"

class AnalyzeBehaviorRequest(BaseModel):
    sessionId: str
    userId: Optional[str] = None
    behavior: BehaviorData

class PredictBehaviorRequest(BaseModel):
    sessionId: str
    behavior: BehaviorData

class EventRequest(BaseModel):
    eventType: str
    userId: Optional[str] = None
    sessionId: str
    timestamp: Optional[int] = None
    context: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None

class BatchEventsRequest(BaseModel):
    events: List[EventRequest]
