import os
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


def main() -> None:
    scopes = ["https://www.googleapis.com/auth/gmail.send"]
    credentials_path = os.getenv("GMAIL_CREDENTIALS_PATH", "credentials_desktop_apps.json")
    token_path = os.getenv("GMAIL_TOKEN_PATH", "token.json")
    flow = InstalledAppFlow.from_client_secrets_file(credentials_path, scopes)
    creds = flow.run_local_server(port=0)
    with open(token_path, "w", encoding="utf-8") as f:
        f.write(creds.to_json())
    build("gmail", "v1", credentials=creds)
    print("Gmail authorization complete. token.json written to:", token_path)


if __name__ == "__main__":
    main()


