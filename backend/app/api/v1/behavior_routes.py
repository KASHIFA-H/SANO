"""
API Routes for Behavioral Monitoring Integration
Endpoints for NovaCart behavioral data and analysis (FastAPI version)
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from typing import Dict, Any, List
import logging
from datetime import datetime

from app.services.behavior_analyzer import BehaviorAnalyzer, BehaviorPredictor
from app.services.chatbot_service import SANOChatbot
from app.schemas.behavior_schemas import (
    AnalyzeBehaviorRequest,
    PredictBehaviorRequest,
    ChatbotRequest,
    ChatbotSuggestionsRequest,
    EventRequest,
    BatchEventsRequest
)

# Configure logging
logger = logging.getLogger(__name__)

# Create FastAPI router
router = APIRouter()

# Initialize services
behavior_analyzer = BehaviorAnalyzer()
behavior_predictor = BehaviorPredictor()
chatbot = SANOChatbot()

# ============================================================================
# BEHAVIOR ANALYSIS ENDPOINTS
# ============================================================================

@router.post("/sano/analyze-behavior/")
async def analyze_behavior(request: AnalyzeBehaviorRequest):
    """
    Analyze user behavior and provide insights
    """
    try:
        behavior_data = request.behavior.dict(exclude_unset=True)
        session_id = request.sessionId
        user_id = request.userId

        # Analyze behavior
        analysis = behavior_analyzer.analyze(behavior_data)

        # Get segment insights
        segment = analysis.get('userSegment')
        insights = behavior_analyzer.get_segment_insights(segment)

        # Predict next action
        prediction = behavior_predictor.predict_next_action(behavior_data)

        # Build response
        response = {
            'success': True,
            'sessionId': session_id,
            'userId': user_id,
            'analysis': analysis,
            'insights': insights,
            'prediction': prediction,
            'timestamp': datetime.utcnow().isoformat(),
        }

        logger.info(f"Behavior analysis completed for session {session_id}", extra={
            'session_id': session_id,
            'user_id': user_id,
            'segment': segment,
        })

        return response

    except Exception as e:
        logger.error(f"Error analyzing behavior: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to analyze behavior")


@router.post("/sano/predict-behavior/")
async def predict_behavior(request: PredictBehaviorRequest):
    """
    Predict user's next likely actions
    """
    try:
        behavior_data = request.behavior.dict(exclude_unset=True)
        prediction = behavior_predictor.predict_next_action(behavior_data)

        return {
            'success': True,
            'prediction': prediction,
        }

    except Exception as e:
        logger.error(f"Error predicting behavior: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to predict behavior")


# ============================================================================
# CHATBOT ENDPOINTS
# ============================================================================

@router.post("/sano/chatbot-response/")
async def chatbot_response(request: ChatbotRequest):
    """
    Get AI chatbot response to user message
    """
    try:
        user_message = request.userMessage
        context = request.context.dict(exclude_unset=True) if request.context else {}

        if not user_message:
            raise HTTPException(status_code=400, detail="User message required")

        # Get chatbot response
        response = chatbot.get_response(user_message, context)

        logger.info(f"Chatbot response generated", extra={
            'session_id': context.get('sessionId'),
            'intent': response.get('intent'),
        })

        return {
            'success': True,
            'response': response['response'],
            'followUp': response['followUp'],
            'intent': response['intent'],
            'confidence': response['confidence'],
            'relatedTopics': response['relatedTopics'],
        }

    except Exception as e:
        logger.error(f"Error generating chatbot response: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate response")


@router.get("/sano/chatbot-help/{page_path:path}")
async def chatbot_help(page_path: str):
    """
    Get contextual help for a specific page
    """
    try:
        page = f"/{page_path}"
        help_content = chatbot.get_help_for_page(page)

        return {
            'success': True,
            'page': page,
            'help': help_content,
        }

    except Exception as e:
        logger.error(f"Error getting page help: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get help")


@router.post("/sano/chatbot-suggestions/")
async def chatbot_suggestions(request: ChatbotSuggestionsRequest):
    """
    Get product suggestions based on user behavior
    """
    try:
        context = request.context.dict(exclude_unset=True) if request.context else {}
        suggestions = chatbot.suggest_products(context)

        return {
            'success': True,
            'suggestions': suggestions,
        }

    except Exception as e:
        logger.error(f"Error generating suggestions: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to generate suggestions")


# ============================================================================
# EVENT LOGGING ENDPOINTS
# ============================================================================

@router.post("/analytics/events/", status_code=201)
async def log_event(request: EventRequest):
    """
    Log a behavior event from the frontend
    """
    try:
        event_type = request.eventType
        user_id = request.userId
        session_id = request.sessionId

        # Log the event
        logger.info(f"Behavior event logged: {event_type}", extra={
            'event_type': event_type,
            'user_id': user_id,
            'session_id': session_id,
            'timestamp': request.timestamp,
        })

        # TODO: Store event in database

        return {
            'success': True,
            'eventType': event_type,
            'recorded': True,
        }

    except Exception as e:
        logger.error(f"Error logging event: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to log event")


@router.post("/analytics/batch-events/", status_code=201)
async def log_batch_events(request: BatchEventsRequest):
    """
    Log multiple behavior events in one request
    """
    try:
        events = request.events

        if len(events) == 0:
            raise HTTPException(status_code=400, detail="No events provided")

        # Log all events
        for event in events:
            logger.info(f"Batch event logged: {event.eventType}", extra={
                'event_type': event.eventType,
                'session_id': event.sessionId,
            })

        # TODO: Store events in database in batch

        return {
            'success': True,
            'eventCount': len(events),
            'recorded': True,
        }

    except Exception as e:
        logger.error(f"Error logging batch events: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to log events")


# ============================================================================
# SESSION ENDPOINTS
# ============================================================================

@router.get("/sessions/{session_id}/summary")
async def get_session_summary(session_id: str):
    """
    Get summary of user behavior for a session
    """
    try:
        summary = {
            'sessionId': session_id,
            'pageViews': 10,
            'duration': 600,
            'cartItems': 2,
            'checkoutAttempts': 1,
            'helpRequested': False,
        }

        return {
            'success': True,
            'summary': summary,
        }

    except Exception as e:
        logger.error(f"Error getting session summary: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get summary")


@router.get("/users/{user_id}/behavior-profile")
async def get_user_behavior_profile(user_id: str):
    """
    Get user's behavior profile
    """
    try:
        profile = {
            'userId': user_id,
            'segment': 'regular',
            'totalSessions': 5,
            'averagePageViews': 8,
            'conversionRate': 0.4,
            'lastActive': '2024-01-15',
        }

        return {
            'success': True,
            'profile': profile,
        }

    except Exception as e:
        logger.error(f"Error getting user profile: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to get profile")


# ============================================================================
# HEALTH CHECK
# ============================================================================

@router.get("/health/behavior-service")
async def health_check():
    """Health check endpoint for behavior service"""
    return {
        'status': 'healthy',
        'service': 'behavior_monitoring',
        'timestamp': datetime.utcnow().isoformat(),
    }
