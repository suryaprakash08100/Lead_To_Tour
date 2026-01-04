import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from auth.google_oauth import get_credentials


if __name__ == "__main__":
    creds = get_credentials()
    print("OAuth setup complete.")
    print("Access token expires at:", creds.expiry)