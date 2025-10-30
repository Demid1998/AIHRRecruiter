from datetime import datetime, timedelta
from typing import Optional, Dict
import os
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from sqlalchemy.orm import Session
from ..models.calendar_token import CalendarToken
from ..config import settings

SCOPES = ['https://www.googleapis.com/auth/calendar.events']


def get_google_calendar_service(user_id: int, db: Session):
    """Get Google Calendar service for a user"""
    # Get token from database
    token_record = db.query(CalendarToken).filter(
        CalendarToken.user_id == user_id,
        CalendarToken.provider == 'google'
    ).first()
    
    if not token_record:
        return None
    
    creds = Credentials(
        token=token_record.access_token,
        refresh_token=token_record.refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.getenv("GOOGLE_CLIENT_ID"),
        client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
        scopes=SCOPES
    )
    
    # Refresh if expired
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        # Update token in database
        token_record.access_token = creds.token
        token_record.expires_at = datetime.fromtimestamp(creds.expiry.timestamp())
        db.commit()
    
    service = build('calendar', 'v3', credentials=creds)
    return service


async def create_calendar_event(
    user_id: int,
    candidate_name: str,
    candidate_email: str,
    role: str,
    meeting_datetime: datetime,
    duration_minutes: int,
    db: Session
) -> Optional[Dict]:
    """
    Create a Google Calendar event with Google Meet link
    
    Returns: Event data including meeting link
    """
    try:
        service = get_google_calendar_service(user_id, db)
        if not service:
            return None
        
        end_datetime = meeting_datetime + timedelta(minutes=duration_minutes)
        
        event = {
            'summary': f'Собеседование: {candidate_name} — {role}',
            'description': f'Интервью организовано AI-HR Recruiter\nКандидат: {candidate_name}\nПозиция: {role}',
            'start': {
                'dateTime': meeting_datetime.isoformat(),
                'timeZone': 'Europe/Moscow',
            },
            'end': {
                'dateTime': end_datetime.isoformat(),
                'timeZone': 'Europe/Moscow',
            },
            'attendees': [
                {'email': candidate_email},
            ],
            'conferenceData': {
                'createRequest': {
                    'requestId': f'meet-{user_id}-{int(datetime.now().timestamp())}',
                    'conferenceSolutionKey': {'type': 'hangoutsMeet'}
                }
            },
            'reminders': {
                'useDefault': False,
                'overrides': [
                    {'method': 'email', 'minutes': 24 * 60},
                    {'method': 'popup', 'minutes': 30},
                ],
            },
        }
        
        event = service.events().insert(
            calendarId='primary',
            body=event,
            conferenceDataVersion=1
        ).execute()
        
        return {
            'event_id': event['id'],
            'meeting_link': event.get('hangoutLink', event.get('htmlLink', '')),
            'event': event
        }
    except Exception as e:
        print(f"Error creating calendar event: {e}")
        return None
