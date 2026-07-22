"""
Shadow Agent Service — Intent Prediction
Analyzes SessionContext records and predicts user intent and friction level.

Design:
  - No external LLM calls — pure deterministic rule engine.
  - Rules map context signal patterns → intent category + label.
  - Confidence score is derived from signal strength.
  - When LLM is integrated (future), this service's predict() method
    is the only place that changes — all callers remain untouched.

Intent categories and labels:
  billing       → billing_issue, refund_request, payment_failed
  delivery      → delivery_delay, tracking_query, wrong_item
  account       → login_issue, password_reset, account_locked
  returns       → return_request, exchange_request
  product       → product_inquiry, feature_question
  support       → general_support, complaint, escalation_request
  navigation    → browsing (low friction, no specific issue)
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import NotFoundError
from app.core.logger import get_logger
from app.modules.intent.models.intent import Intent
from app.modules.intent.repositories.intent_repository import IntentRepository
from app.modules.intent.schemas.intent_schemas import (
    FrictionLevel,
    IntentResponse,
    ShadowAgentResponse,
)
from app.modules.monitoring.models.session_context import SessionContext
from app.modules.monitoring.repositories.context_repository import ContextRepository
from app.modules.sessions.repositories.session_repository import SessionRepository
from app.modules.users.models.user import User

logger = get_logger(__name__)

_MODEL_NAME = "sano-rule-engine"
_MODEL_VERSION = "1.0"


class ShadowAgentService:
    def __init__(self, db: AsyncSession) -> None:
        self._intent_repo = IntentRepository(db)
        self._context_repo = ContextRepository(db)
        self._session_repo = SessionRepository(db)

    # -------------------------------------------------------
    # Predict intent for a session
    # -------------------------------------------------------

    async def predict(
        self,
        session_id: uuid.UUID,
        current_user: User,
        confidence_threshold: Optional[float] = None,
    ) -> ShadowAgentResponse:
        """
        Reads the SessionContext for this session, runs the rule engine,
        stores / updates the Intent record, and returns a ShadowAgentResponse.
        """
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        ctx = await self._context_repo.get_by_session(session_id)
        if not ctx:
            raise NotFoundError(
                "No context found for this session. "
                "Call POST /context/sessions/{id}/process first."
            )

        threshold = confidence_threshold or settings.CONFIDENCE_THRESHOLD

        # --- Run rule engine ---
        predicted_intent, category, confidence = self._run_rules(ctx)
        threshold_met = confidence >= threshold

        # --- Friction assessment ---
        friction = self._assess_friction(ctx)

        # --- Zero-query eligible: confident + friction indicates a real issue ---
        zero_query_eligible = threshold_met and friction.level != "low"

        # --- Upsert intent record ---
        existing = await self._intent_repo.get_by_session(session_id)
        now = datetime.now(timezone.utc)

        if existing:
            await self._intent_repo.update_fields(
                existing,
                predicted_intent=predicted_intent,
                intent_category=category,
                confidence_score=round(confidence, 4),
                threshold_met=threshold_met,
                model_name=_MODEL_NAME,
                model_version=_MODEL_VERSION,
                triggered_at=now,
            )
            intent_record = existing
        else:
            intent_record = Intent(
                session_id=session_id,
                predicted_intent=predicted_intent,
                intent_category=category,
                confidence_score=round(confidence, 4),
                threshold_met=threshold_met,
                model_name=_MODEL_NAME,
                model_version=_MODEL_VERSION,
                triggered_at=now,
            )
            await self._intent_repo.upsert(intent_record)

        logger.info(
            f"Intent predicted: session={session_id} "
            f"intent={predicted_intent} confidence={confidence:.3f} "
            f"threshold_met={threshold_met}"
        )

        return ShadowAgentResponse(
            session_id=str(session_id),
            intent=IntentResponse.from_orm(intent_record),
            friction=friction,
            zero_query_eligible=zero_query_eligible,
            predicted_at=now,
        )

    # -------------------------------------------------------
    # Get last stored prediction
    # -------------------------------------------------------

    async def get_prediction(
        self, session_id: uuid.UUID, current_user: User
    ) -> IntentResponse:
        session = await self._session_repo.get_by_id(session_id)
        if not session:
            raise NotFoundError(f"Session {session_id} not found.")
        self._assert_access(session, current_user)

        intent = await self._intent_repo.get_by_session(session_id)
        if not intent:
            raise NotFoundError(
                "No prediction found. Call POST /intent/sessions/{id}/predict first."
            )
        return IntentResponse.from_orm(intent)

    # -------------------------------------------------------
    # Rule engine — maps context signals to intent
    # -------------------------------------------------------

    @staticmethod
    def _run_rules(
        ctx: SessionContext,
    ) -> tuple[str, str, float]:
        """
        Returns (predicted_intent, category, confidence_score).

        Rule priority (highest wins):
          1. Frustrated + many clicks + billing/checkout page → billing_issue
          2. Frustrated + many clicks + order/delivery page  → delivery_delay
          3. Many keyboard events + short session            → login_issue
          4. High page navigation, low scroll                → browsing
          5. Low engagement, frustrated                      → complaint
          6. Default: general_support
        """
        is_frustrated = ctx.is_frustrated == "true"
        pages = []
        if ctx.pages_visited_json:
            import json
            try:
                pages = json.loads(ctx.pages_visited_json)
            except Exception:
                pages = []
        pages_lower = " ".join(pages).lower()

        clicks = ctx.mouse_click_count
        keyboard = ctx.keyboard_activity_count
        nav = ctx.page_navigation_count
        scroll = ctx.scroll_count
        duration = ctx.active_duration_seconds
        engagement = ctx.engagement_score

        # ---- Rule 1: billing issue ----
        billing_signals = any(k in pages_lower for k in
                               ["billing", "payment", "invoice", "checkout", "refund"])
        if is_frustrated and clicks >= 5 and billing_signals:
            confidence = min(0.65 + (clicks / 30.0) + (0.1 if duration < 30 else 0), 0.97)
            return "billing_issue", "billing", confidence

        # ---- Rule 2: delivery issue ----
        delivery_signals = any(k in pages_lower for k in
                                ["order", "delivery", "track", "shipment", "shipping"])
        if is_frustrated and clicks >= 4 and delivery_signals:
            confidence = min(0.62 + (clicks / 30.0), 0.95)
            return "delivery_delay", "delivery", confidence

        # ---- Rule 3: account / login issue ----
        account_signals = any(k in pages_lower for k in
                               ["login", "password", "account", "signin", "forgot"])
        if keyboard >= 8 and duration < 60 and account_signals:
            confidence = min(0.60 + (keyboard / 50.0), 0.93)
            return "login_issue", "account", confidence

        # ---- Rule 4: return / exchange ----
        return_signals = any(k in pages_lower for k in
                              ["return", "exchange", "refund"])
        if return_signals and nav >= 2:
            confidence = min(0.58 + (nav / 10.0), 0.90)
            return "return_request", "returns", confidence

        # ---- Rule 5: frustrated, low engagement → complaint ----
        if is_frustrated and engagement < 0.2:
            confidence = min(0.55 + (clicks / 40.0), 0.85)
            return "complaint", "support", confidence

        # ---- Rule 6: high nav, low scroll → browsing ----
        if nav >= 3 and scroll == 0 and not is_frustrated:
            return "browsing", "navigation", 0.50

        # ---- Default ----
        confidence = max(0.30, min(engagement * 0.8, 0.55))
        return "general_support", "support", confidence

    # -------------------------------------------------------
    # Friction assessment
    # -------------------------------------------------------

    @staticmethod
    def _assess_friction(ctx: SessionContext) -> FrictionLevel:
        """
        Returns FrictionLevel based on context signals.
        level: low | medium | high
        """
        signals: list[str] = []
        score = 0.0

        is_frustrated = ctx.is_frustrated == "true"
        if is_frustrated:
            signals.append("frustrated_clicking_pattern")
            score += 0.40

        if ctx.mouse_click_count >= 10:
            signals.append(f"high_click_count ({ctx.mouse_click_count})")
            score += 0.20

        if ctx.active_duration_seconds < 10 and ctx.total_events > 3:
            signals.append("very_short_session")
            score += 0.15

        if ctx.window_blur_count >= 3:
            signals.append(f"repeated_window_blur ({ctx.window_blur_count}x)")
            score += 0.10

        if ctx.max_scroll_depth_pct == 0 and ctx.total_events > 2:
            signals.append("no_scrolling_detected")
            score += 0.10

        if ctx.page_navigation_count >= 5:
            signals.append(f"excessive_page_navigation ({ctx.page_navigation_count})")
            score += 0.10

        score = min(score, 1.0)

        if score >= 0.55:
            level = "high"
        elif score >= 0.25:
            level = "medium"
        else:
            level = "low"
            if not signals:
                signals.append("normal_browsing_behavior")

        return FrictionLevel(level=level, score=round(score, 3), signals=signals)

    # -------------------------------------------------------
    # Access control
    # -------------------------------------------------------

    @staticmethod
    def _assert_access(session, user: User) -> None:
        if user.role == "agent" and session.created_by_id != user.id:
            from app.core.exceptions import AuthorizationError
            raise AuthorizationError("You do not have access to this session.")
