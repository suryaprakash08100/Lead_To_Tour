from __future__ import annotations

from datetime import timezone
from typing import Any, Dict, List

from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow

from settings import get_settings


SCOPES = [
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/spreadsheets",
]


class GoogleSheetsClient:
    """
    Lightweight Google Sheets logger.

    Used for:
    - Lead logs
    - Tour logs
    - Funnel visibility for SMBs
    """

    def __init__(self):
        self.settings = get_settings()
        self.service = self._build_service()

    # ============================
    # Internal
    # ============================

    def _build_service(self):
        creds = Credentials.from_authorized_user_file(
            self.settings.google_token_path,
            SCOPES,
        )

        return build(
            "sheets",
            "v4",
            credentials=creds,
        )

    # ============================
    # Public API
    # ============================

    def append_row(self, values: List[Any]) -> None:
        """
        Append a row to the configured sheet.
        """

        body = {
            "values": [values],
        }

        self.service.spreadsheets().values().append(
            spreadsheetId=self.settings.google_sheet_id,
            range=f"{self.settings.google_sheet_tab}!A:N",
            valueInputOption="USER_ENTERED",
            body=body,
        ).execute()
