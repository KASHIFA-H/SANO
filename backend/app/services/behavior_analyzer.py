"""
Behavior Analysis Service for NovaCart Integration
Analyzes user behavior patterns and provides insights
"""

import json
from typing import Dict, List, Any
from datetime import datetime, timedelta
import numpy as np
from enum import Enum


class UserSegment(str, Enum):
    """User behavior segments"""
    NEW_USER = "new_user"
    REGULAR = "regular"
    POWER_USER = "power_user"
    STRUGGLING = "struggling"
    AT_RISK = "at_risk"


class RiskLevel(str, Enum):
    """Conversion risk levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class BehaviorAnalyzer:
    """
    Analyzes user behavior data to provide actionable insights
    """

    def __init__(self):
        self.segment_thresholds = {
            'new_user': {'max_pages': 5},
            'power_user': {'min_pages': 50},
            'struggling': {'revisit_threshold': 3},
            'at_risk': {'checkout_threshold': 3, 'min_cart': 1}
        }

    def analyze(self, behavior_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze user behavior and provide insights

        Args:
            behavior_data: User behavior dictionary

        Returns:
            Analysis results with segment, risk level, and recommendations
        """
        # Extract key metrics
        page_views = len(behavior_data.get('pageVisitHistory', []))
        revisits = len(behavior_data.get('frequentlyRevisitedPages', []))
        cart_attempts = behavior_data.get('cartInteractionAttempts', 0)
        checkout_attempts = behavior_data.get('checkoutAttempts', 0)
        inactivity_duration = behavior_data.get('inactivityDuration', 0)

        # Calculate scores
        activity_score = self._calculate_activity_score(page_views, inactivity_duration)
        struggle_score = self._calculate_struggle_score(revisits, cart_attempts)
        conversion_risk = self._calculate_conversion_risk(checkout_attempts, cart_attempts, page_views)

        # Classify user
        segment = self._classify_segment(page_views, revisits, checkout_attempts, cart_attempts)
        risk_level = self._classify_risk_level(conversion_risk)

        # Generate recommendations
        recommended_actions = self._get_recommended_actions(segment, struggle_score, checkout_attempts)
        suggested_help = self._suggest_help_type(segment, struggle_score, checkout_attempts)

        return {
            'userSegment': segment,
            'riskLevel': risk_level,
            'scores': {
                'activity': activity_score,
                'struggle': struggle_score,
                'conversionRisk': conversion_risk,
            },
            'suggestedHelp': suggested_help,
            'recommendedActions': recommended_actions,
            'analysis': {
                'pageViews': page_views,
                'revisitCount': revisits,
                'cartInteractions': cart_attempts,
                'checkoutAttempts': checkout_attempts,
            },
            'timestamp': datetime.utcnow().isoformat(),
        }

    def _calculate_activity_score(self, page_views: int, inactivity_ms: int) -> float:
        """Calculate user activity score (0-100)"""
        # More page views = higher activity
        activity = min(page_views * 2, 50)

        # Recent inactivity reduces score
        inactivity_penalty = min(inactivity_ms / (60 * 1000), 50)  # Max 50 point penalty

        return max(0, min(100, activity - inactivity_penalty))

    def _calculate_struggle_score(self, revisits: int, cart_attempts: int) -> float:
        """Calculate struggle score (0-100)"""
        # More revisits = more struggle
        revisit_score = revisits * 20

        # Many cart attempts without progress = struggle
        cart_struggle = min(cart_attempts * 10, 50)

        return min(100, revisit_score + cart_struggle)

    def _calculate_conversion_risk(self, checkout_attempts: int, cart_attempts: int, page_views: int) -> float:
        """Calculate conversion risk score (0-100)"""
        if cart_attempts == 0:
            return 100.0  # No cart activity = high risk

        if checkout_attempts >= 3:
            return 80.0  # Many failed attempts = high risk

        if checkout_attempts > 0 and page_views > 10:
            return 30.0  # Attempted checkout but many page views = medium risk

        if cart_attempts > 0:
            return 20.0  # Has cart items = low risk

        return 50.0  # Default medium risk

    def _classify_segment(self, page_views: int, revisits: int, checkout_attempts: int, cart_attempts: int) -> str:
        """Classify user into segment"""
        # New user: very few page views
        if page_views < 5:
            return UserSegment.NEW_USER

        # Power user: many page views, good conversion path
        if page_views > 50 and checkout_attempts <= 1 and cart_attempts > 0:
            return UserSegment.POWER_USER

        # Struggling: revisiting pages frequently
        if revisits >= 3 or (checkout_attempts >= 2 and cart_attempts > 0):
            return UserSegment.STRUGGLING

        # At-risk: added to cart but struggling with checkout
        if cart_attempts > 0 and checkout_attempts >= 3:
            return UserSegment.AT_RISK

        # Regular user
        return UserSegment.REGULAR

    def _classify_risk_level(self, risk_score: float) -> str:
        """Classify risk level"""
        if risk_score >= 70:
            return RiskLevel.HIGH
        elif risk_score >= 40:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW

    def _get_recommended_actions(self, segment: str, struggle_score: float, checkout_attempts: int) -> List[str]:
        """Get recommended actions based on segment and metrics"""
        actions = []

        if segment == UserSegment.NEW_USER:
            actions.extend([
                'show_welcome_guide',
                'offer_product_recommendations',
                'highlight_popular_items',
            ])

        if segment == UserSegment.STRUGGLING or struggle_score > 50:
            actions.extend([
                'show_navigation_help',
                'offer_filter_guide',
                'suggest_search',
            ])

        if segment == UserSegment.AT_RISK or checkout_attempts >= 2:
            actions.extend([
                'show_checkout_guide',
                'offer_address_save',
                'highlight_security',
                'show_payment_options',
            ])

        if segment == UserSegment.POWER_USER:
            actions.extend([
                'show_advanced_features',
                'offer_loyalty_program',
                'suggest_wishlist',
            ])

        return list(set(actions))  # Remove duplicates

    def _suggest_help_type(self, segment: str, struggle_score: float, checkout_attempts: int) -> str:
        """Suggest type of help to offer"""
        if checkout_attempts >= 2:
            return 'checkout_guide'

        if struggle_score > 50:
            return 'navigation_help'

        if segment == UserSegment.NEW_USER:
            return 'welcome_guide'

        return 'general_help'

    def get_segment_insights(self, segment: str) -> Dict[str, Any]:
        """Get insights for a specific user segment"""
        insights_map = {
            UserSegment.NEW_USER: {
                'characteristics': 'First-time visitor, exploring site',
                'needs': ['Welcome', 'Guidance', 'Product discovery'],
                'engagement_strategy': 'Educational content and guided tours',
            },
            UserSegment.REGULAR: {
                'characteristics': 'Familiar with site, browses regularly',
                'needs': ['Deals', 'Recommendations', 'Easy checkout'],
                'engagement_strategy': 'Personalized recommendations and promotions',
            },
            UserSegment.POWER_USER: {
                'characteristics': 'Frequent visitor, confident user',
                'needs': ['Advanced features', 'Loyalty rewards', 'New products'],
                'engagement_strategy': 'VIP features and exclusive access',
            },
            UserSegment.STRUGGLING: {
                'characteristics': 'Confused or lost, revisiting pages',
                'needs': ['Help', 'Guidance', 'Clear navigation'],
                'engagement_strategy': 'Proactive assistance and clear instructions',
            },
            UserSegment.AT_RISK: {
                'characteristics': 'Intent to buy but struggling with checkout',
                'needs': ['Support', 'Reassurance', 'Alternative payment'],
                'engagement_strategy': 'One-on-one support and problem solving',
            },
        }

        return insights_map.get(segment, {})


class BehaviorPredictor:
    """
    Predicts user behavior and likely next actions
    """

    def __init__(self):
        self.page_transition_patterns = {}

    def predict_next_action(self, behavior_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Predict what user is likely to do next

        Args:
            behavior_data: User behavior dictionary

        Returns:
            Prediction with confidence score
        """
        current_page = behavior_data.get('currentPage', '/')
        page_history = behavior_data.get('pageVisitHistory', [])
        cart_items = behavior_data.get('cartInteractionAttempts', 0)

        # Analyze page transition patterns
        likely_next_page = self._predict_next_page(current_page, page_history)
        action_probability = self._calculate_action_probability(page_history, cart_items)

        return {
            'likelyNextPage': likely_next_page,
            'actionProbabilities': action_probability,
            'confidence': 0.75,
            'timestamp': datetime.utcnow().isoformat(),
        }

    def _predict_next_page(self, current_page: str, history: List[Dict]) -> str:
        """Predict next page based on patterns"""
        # If on product page, likely to go back to shop
        if '/product' in current_page:
            return '/shop'

        # If on shop page, likely to view product
        if '/shop' in current_page:
            return '/product/[first-product]'

        # If on home, likely to go to shop
        if '/' == current_page:
            return '/shop'

        # If on cart, likely to checkout
        if '/cart' in current_page:
            return '/checkout'

        return '/shop'  # Default fallback

    def _calculate_action_probability(self, history: List[Dict], cart_items: int) -> Dict[str, float]:
        """Calculate probability of different user actions"""
        probabilities = {
            'continue_browsing': 0.4,
            'add_to_cart': 0.3,
            'proceed_to_checkout': 0.2,
            'abandon_session': 0.1,
        }

        # Adjust based on cart items
        if cart_items > 0:
            probabilities['proceed_to_checkout'] = 0.5
            probabilities['continue_browsing'] = 0.3
            probabilities['add_to_cart'] = 0.1

        # Adjust based on history length
        if len(history) > 20:
            probabilities['abandon_session'] = 0.3
            probabilities['continue_browsing'] = 0.2

        return probabilities
