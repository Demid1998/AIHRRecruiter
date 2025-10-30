import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Optional
from sqlalchemy.orm import Session
from ..config import settings
from ..models.email_log import EmailLog


# Email templates
INVITE_TEMPLATE_HTML = """
<!doctype html>
<html>
  <head>
    <meta charset="utf-8"/>
    <title>Приглашение на собеседование — {company}</title>
  </head>
  <body style="font-family:Arial, sans-serif; color:#111;">
    <table width="100%" cellpadding="0" cellspacing="0">
      <tr><td align="center">
        <table width="600" cellpadding="20" cellspacing="0" style="border:1px solid #eee;">
          <tr><td>
            <h2>Здравствуйте, {candidate_name}!</h2>
            <p>Спасибо за вашу заявку на позицию <strong>{role}</strong> в компании <strong>{company}</strong>.</p>
            <p>Мы хотим пригласить вас на собеседование:</p>
            <ul>
              <li><strong>Дата:</strong> {meeting_date}</li>
              <li><strong>Время:</strong> {meeting_time}</li>
              <li><strong>Длительность:</strong> {duration_min} минут</li>
              <li><strong>Формат:</strong> {meeting_location}</li>
            </ul>
            <p>Ссылка на встречу: <a href="{meeting_link}">{meeting_link}</a></p>
            <p>С уважением,<br/>Команда HR, {company}</p>
          </td></tr>
        </table>
      </td></tr>
    </table>
  </body>
</html>
"""

REJECT_TEMPLATE_HTML = """
<!doctype html>
<html>
  <body style="font-family:Arial, sans-serif;">
    <h2>Здравствуйте, {candidate_name}</h2>
    <p>Спасибо за участие в отборе на позицию {role}. К сожалению, на текущий момент мы не можем продолжить с вами процесс.</p>
    <p>Мы подготовили подборку материалов, которые могут помочь усилить ваше резюме и навыки.</p>
    <p>Через 30 дней вы можете подать новую заявку — мы будем рады рассмотреть вас снова.</p>
    <p>Удачи и всего хорошего.<br/>Команда HR, {company}</p>
  </body>
</html>
"""

CONFIRMATION_TEMPLATE_HTML = """
<p>Здравствуйте, {candidate_name}!</p>
<p>Спасибо — мы получили ваше резюме на позицию {role}. Мы свяжемся с вами в течение 3 рабочих дней.</p>
<p>С уважением,<br/>Команда HR, {company}</p>
"""


async def send_email(
    to_email: str,
    subject: str,
    html_body: str,
    candidate_id: Optional[int] = None,
    db: Optional[Session] = None
) -> bool:
    """
    Send email via SMTP and log to database
    """
    try:
        message = MIMEMultipart("alternative")
        message["From"] = settings.SMTP_FROM
        message["To"] = to_email
        message["Subject"] = subject
        
        html_part = MIMEText(html_body, "html")
        message.attach(html_part)
        
        # Send email
        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            use_tls=True
        )
        
        # Log to database
        if db and candidate_id:
            email_log = EmailLog(
                candidate_id=candidate_id,
                email_to=to_email,
                subject=subject,
                body=html_body[:1000],  # Store first 1000 chars
                status="sent"
            )
            db.add(email_log)
            db.commit()
        
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        
        # Log error to database
        if db and candidate_id:
            email_log = EmailLog(
                candidate_id=candidate_id,
                email_to=to_email,
                subject=subject,
                body=html_body[:1000],
                status=f"failed: {str(e)}"
            )
            db.add(email_log)
            db.commit()
        
        return False


async def send_invite_email(
    candidate_name: str,
    candidate_email: str,
    role: str,
    meeting_date: str,
    meeting_time: str,
    duration_min: int,
    meeting_link: str,
    candidate_id: Optional[int] = None,
    db: Optional[Session] = None
) -> bool:
    """Send interview invitation email"""
    html_body = INVITE_TEMPLATE_HTML.format(
        candidate_name=candidate_name,
        role=role,
        company=settings.COMPANY_NAME,
        meeting_date=meeting_date,
        meeting_time=meeting_time,
        duration_min=duration_min,
        meeting_location="Google Meet",
        meeting_link=meeting_link
    )
    
    subject = f"Приглашение на собеседование - {role}"
    return await send_email(candidate_email, subject, html_body, candidate_id, db)


async def send_rejection_email(
    candidate_name: str,
    candidate_email: str,
    role: str,
    candidate_id: Optional[int] = None,
    db: Optional[Session] = None
) -> bool:
    """Send rejection email"""
    html_body = REJECT_TEMPLATE_HTML.format(
        candidate_name=candidate_name,
        role=role,
        company=settings.COMPANY_NAME
    )
    
    subject = f"Обновление по заявке - {role}"
    return await send_email(candidate_email, subject, html_body, candidate_id, db)


async def send_confirmation_email(
    candidate_name: str,
    candidate_email: str,
    role: str,
    candidate_id: Optional[int] = None,
    db: Optional[Session] = None
) -> bool:
    """Send confirmation email after resume submission"""
    html_body = CONFIRMATION_TEMPLATE_HTML.format(
        candidate_name=candidate_name,
        role=role,
        company=settings.COMPANY_NAME
    )
    
    subject = f"Подтверждение получения резюме - {role}"
    return await send_email(candidate_email, subject, html_body, candidate_id, db)
