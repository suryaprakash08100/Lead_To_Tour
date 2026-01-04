from __future__ import annotations

from domain.models.leads import Lead
from domain.models.tour import Tour
from services.notifications.email_client import EmailClient
from services.notifications import templates


class EmailNotificationService:
    """
    Business-level email notifications.
    """

    def __init__(self):
        self.client = EmailClient()

    def send_lead_confirmation(
        self,
        *,
        lead: Lead,
        tour: Tour,
    ) -> None:
        if not lead.email:
            return

        subject = "Your Gym Tour is Confirmed 💪"

        body = templates.tour_reminder_24h(
            name=lead.name or "there",
            start_time=tour.start_time.strftime("%d %b %Y, %I:%M %p"),
        )

        self.client.send(
            to_email=lead.email,
            subject=subject,
            body=body,
        )

    def send_staff_alert(
        self,
        *,
        lead: Lead,
        tour: Tour,
        staff_email: str,
    ) -> None:
        subject = "📅 New Tour Booked"

        body = f"""
New gym tour booked.

Name: {lead.name}
Phone: {lead.phone}
Email: {lead.email}
Goal: {lead.fitness_goal}

Tour Time:
{tour.start_time.strftime("%d %b %Y, %I:%M %p")}
"""

        self.client.send(
            to_email=staff_email,
            subject=subject,
            body=body,
        )
