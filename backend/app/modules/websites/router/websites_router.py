import uuid
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from datetime import datetime

from app.core.dependencies import get_db
from app.modules.websites.models.website import Website
from app.modules.websites.schemas.website_schema import WebsiteCreate, WebsiteResponse, BehaviorEventCreate, SanoConfigResponse
from app.modules.monitoring.models.behavior_event import BehaviorEvent
from app.modules.sessions.models.session import Session

router = APIRouter()

@router.post("/", response_model=WebsiteResponse)
async def register_website(website_in: WebsiteCreate, db: AsyncSession = Depends(get_db)):
    website_id = f"sano_{uuid.uuid4().hex[:12]}"
    new_website = Website(
        name=website_in.name,
        url=website_in.url,
        website_id=website_id,
        status="Connected",
        enabled=True
    )
    db.add(new_website)
    await db.commit()
    await db.refresh(new_website)
    return new_website

@router.get("/", response_model=List[WebsiteResponse])
async def list_websites(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Website))
    return result.scalars().all()

@router.get("/{website_id}/config", response_model=SanoConfigResponse)
async def get_config(website_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Website).where(Website.website_id == website_id))
    website = result.scalar_one_or_none()
    if not website:
        raise HTTPException(status_code=404, detail="Website not found")
    
    return SanoConfigResponse(
        enabled=website.enabled,
        theme={"primary": "#c41f6e", "secondary": "#a01555"},
        logo="/sano-logo.png",
        behavior_rules={
            "inactivity_threshold_ms": 20000,
            "rage_click_count": 4,
            "navigation_loop_count": 3
        }
    )

@router.post("/{website_id}/events")
async def track_event(website_id: str, event_in: BehaviorEventCreate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Website).where(Website.website_id == website_id))
    website = result.scalar_one_or_none()
    if not website:
        raise HTTPException(status_code=404, detail="Website not found")
        
    # Mocking session for analytics tracking in prototype
    res_session = await db.execute(select(Session).limit(1))
    session = res_session.scalar_one_or_none()
    if not session:
        session = Session(title="Guest Integration Session")
        db.add(session)
        await db.commit()
        await db.refresh(session)
        
    new_event = BehaviorEvent(
        session_id=session.id,
        event_type=event_in.event_type,
        page_url=event_in.page_url,
        page_title=event_in.page_title,
        metadata_json=event_in.metadata_json,
        client_timestamp=datetime.utcnow()
    )
    db.add(new_event)
    await db.commit()
    
    # Behavior Engine Rules
    action = None
    message = None
    
    if event_in.event_type == "inactivity":
        action = "open_chat"
        message = "We noticed you haven't been active for a while. Are you looking for anything specific?"
    elif event_in.event_type == "rage_click":
        action = "open_chat"
        message = "It looks like you're frustrated. Are you having trouble clicking on something?"
    elif event_in.event_type == "checkout_hesitation":
        action = "open_chat"
        message = "Need help with checkout? Let me know if you have any questions."
    elif event_in.event_type == "navigation_loop":
        action = "open_chat"
        message = "It looks like you're searching for something. Can I help you find it?"
        
    return {"status": "success", "action": action, "message": message}

@router.delete("/{website_id}")
async def delete_website(website_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Website).where(Website.website_id == website_id))
    website = result.scalar_one_or_none()
    if not website:
        raise HTTPException(status_code=404, detail="Website not found")
        
    await db.delete(website)
    await db.commit()
    return {"status": "success", "message": "Website deleted successfully"}

