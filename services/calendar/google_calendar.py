from __future__ import annotations

import os
from typing import Optional

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from settings import get_settings


settings = get_settings()

# ============================
# Google OAuth Scopes
# ============================

SCOPES = [
    "https://www.googleapis.com/auth/calendar",
]


class GoogleCalendarClient:
    """
    Google Calendar API client using OAuth credentials.

    Responsibilities:
    - Load OAuth credentials
    - Refresh token if expired
    - Create authenticated Calendar service

    This class does NOT:
    - Decide slots
    - Apply business rules
    - Book events
    """

    def __init__(self):
        self.credentials: Optional[Credentials] = None
        self.service = None

        self._authenticate()

    # ============================
    # Authentication
    # ============================

    def _authenticate(self) -> None:
        """
        Load credentials from token.json or run OAuth flow if needed.
        """

        token_path = settings.google_token_path
        creds_path = settings.google_credentials_path

        creds = None

        # Load existing token
        if os.path.exists(token_path):
            creds = Credentials.from_authorized_user_file(
                token_path,
                SCOPES,
            )

        # Refresh or re-authenticate
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    creds_path,
                    SCOPES,
                )
                creds = flow.run_local_server(port=0)

            # Save token for future use
            with open(token_path, "w") as token_file:
                token_file.write(creds.to_json())

        self.credentials = creds

        # Build Calendar API service
        self.service = build(
            "calendar",
            "v3",
            credentials=self.credentials,
            cache_discovery=False,
        )

    # ============================
    # Public API
    # ============================

    def get_service(self):
        """
        Return authenticated Google Calendar service.
        """
        if not self.service:
            raise RuntimeError("Google Calendar service not initialized")

        return self.service
