"""
SANO Chatbot Service for NovaCart
AI-powered conversational assistance for e-commerce support
"""

import os
import json
import logging
from typing import Dict, List, Any
from datetime import datetime
from enum import Enum
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class IntentType(str, Enum):
    """User intent classifications"""
    PRODUCT_SEARCH = "product_search"
    PRODUCT_INFO = "product_info"
    CART_HELP = "cart_help"
    CHECKOUT_HELP = "checkout_help"
    SHIPPING = "shipping"
    RETURNS = "returns"
    PAYMENT = "payment"
    ACCOUNT = "account"
    GENERAL = "general"

class SANOChatbot:
    """
    AI-powered chatbot service integrated with SANO
    Provides context-aware responses using OpenAI
    """

    def __init__(self):
        self.api_key = os.getenv("LLM_API_KEY", "ollama")
        self.model = os.getenv("LLM_MODEL", "llama3")
        self.provider = os.getenv("LLM_PROVIDER", "openai")
        
        try:
            if self.provider == "ollama" or self.api_key == "ollama":
                self.client = OpenAI(
                    api_key="ollama", 
                    base_url="http://localhost:11434/v1"
                )
            elif self.api_key:
                self.client = OpenAI(api_key=self.api_key)
            else:
                self.client = None
                logger.warning("No LLM_API_KEY found in environment variables. Chatbot will use fallback responses.")
        except Exception as e:
            logger.error(f"Failed to initialize OpenAI client: {e}")
            self.client = None

    def get_response(self, user_message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate AI response to user message using OpenAI
        """
        if not self.client:
            return self._get_fallback_response(user_message, context)
            
        lower_msg = user_message.lower()
        if "what is sano" in lower_msg or "who are you" in lower_msg or "what do you do" in lower_msg:
            return {
                'response': "Hi there! SANO stands for SENTIENCE-AWARE NEURAL ORCHESTRATOR. I am an advanced AI assistant designed to seamlessly integrate into any platform. I provide sentience-aware, intelligent customer support, behavioral tracking, and smart interactions.",
                'followUp': "How can I help you today?",
                'intent': IntentType.GENERAL,
                'relatedTopics': ['About Us', 'Features'],
                'confidence': 1.0,
                'timestamp': datetime.utcnow().isoformat(),
            }
            
        system_prompt = f"""
You are the SANO (Sentience-Aware Neural Orchestrator) AI Assistant.
Your goal is to provide extremely helpful, empathetic, and concise support.
You are currently deployed on NovaCart (an e-commerce platform), but you also help users understand how to integrate SANO into their own websites.
You have access to the user's real-time behavioral context. Use it to personalize your response.

USER CONTEXT:
- Current Page: {context.get('currentPage', 'Unknown')}
- Items in Cart (Interactions): {context.get('cartInteractionAttempts', 0)}
- Recent Page History: {context.get('pageVisitHistory', [])}
- User Segment: {context.get('userSegment', 'regular')}

KNOWLEDGE BASE SUMMARY:
- SANO Integration: SANO provides a live analytics engine and an embeddable chat widget. You can connect your website by registering it on the SANO dashboard and injecting the script tag.
- Shipping: Standard (5-7 days) is free over $50. Express (2-3 days).
- Returns: 30-day return policy. Items must be unused. Free return shipping.
- Payment: We accept major credit cards, PayPal, Apple Pay, Google Pay.

Based on the user's query and their context, respond in JSON format with the following fields:
1. "response": Your empathetic, helpful response to the user. Do not use markdown that breaks UI.
2. "followUp": A short follow-up question to keep the conversation engaging.
3. "intent": The primary intent of the user (e.g., "shipping", "returns", "product_search", "checkout_help").
4. "relatedTopics": A list of 3 strings of related topics (e.g., ["Tracking", "Delivery"]).
5. "confidence": A float between 0.0 and 1.0 indicating your confidence in the answer.

OUTPUT MUST BE VALID JSON.
"""

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                response_format={ "type": "json_object" },
                temperature=0.7
            )
            
            raw_response = completion.choices[0].message.content
            parsed = json.loads(raw_response)
            
            return {
                'response': parsed.get('response', 'I am sorry, I could not understand that.'),
                'followUp': parsed.get('followUp', 'Is there anything else I can help with?'),
                'intent': parsed.get('intent', 'general'),
                'relatedTopics': parsed.get('relatedTopics', ['Support', 'FAQ']),
                'confidence': parsed.get('confidence', 0.8),
                'timestamp': datetime.utcnow().isoformat(),
            }
            
        except Exception as e:
            logger.error(f"OpenAI API Error: {str(e)}")
            return self._get_fallback_response(user_message, context)

    def _get_fallback_response(self, user_message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback response if OpenAI fails or is not configured"""
        
        # Determine if this is a general greeting or specific query
        lower_msg = user_message.lower()
        
        if "what is sano" in lower_msg or "who are you" in lower_msg or "what do you do" in lower_msg:
            return {
                'response': "Hi there! SANO stands for Simplified Artificial Narrator for Online - it's me, an AI assistant designed to help you with any questions or concerns you may have about our e-commerce platform. I'm here to provide you with fast and friendly support.",
                'followUp': "How can I help you today?",
                'intent': IntentType.GENERAL,
                'relatedTopics': ['About Us', 'Features'],
                'confidence': 0.9,
                'timestamp': datetime.utcnow().isoformat(),
            }
            
        return {
            'response': "Hello! I am Sano. Our AI services are currently undergoing maintenance, but our support team is available to help!",
            'followUp': "Would you like me to connect you to a human agent?",
            'intent': IntentType.GENERAL,
            'relatedTopics': ['Support', 'Contact Us'],
            'confidence': 0.5,
            'timestamp': datetime.utcnow().isoformat(),
        }
        
    def get_help_for_page(self, page_path: str) -> Dict[str, Any]:
        """Get contextual help for a specific page"""
        page_help = {
            '/': {
                'title': 'Welcome to NovaCart',
                'help': 'Browse our products using the navigation menu or search bar.',
                'actions': ['Start Shopping', 'View Deals'],
            },
            '/shop': {
                'title': 'Shop Products',
                'help': 'Use filters and search to find what you\'re looking for.',
                'actions': ['Apply Filters', 'Search Products'],
            },
            '/cart': {
                'title': 'Your Cart',
                'help': 'Review items, apply coupons, and proceed to checkout.',
                'actions': ['Apply Coupon', 'Update Quantities'],
            },
            '/checkout': {
                'title': 'Checkout',
                'help': 'Enter shipping and payment details to complete your purchase.',
                'actions': ['Enter Address', 'Choose Shipping'],
            }
        }
        return page_help.get(page_path, {
            'title': 'How can we help?',
            'help': 'Our support team is here to assist you.',
            'actions': ['Contact Support'],
        })

    def suggest_products(self, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Suggest products based on user behavior and context"""
        return [
            {
                'type': 'deals',
                'title': 'Limited time deals',
                'description': 'Check out our current promotions',
            }
        ]
