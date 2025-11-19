import os
import json
from typing import Optional

# Try importing Google libraries, handle failure gracefully for demo environment
try:
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    GOOGLE_LIBS_AVAILABLE = True
except ImportError:
    GOOGLE_LIBS_AVAILABLE = False
    print("Google API libraries not found. Drive integration will be mocked.")

class DriveIntegrator:
    def __init__(self, credentials_path: str = "credentials.json"):
        self.credentials_path = credentials_path
        self.service = None
        self.folder_id = None
        
        if GOOGLE_LIBS_AVAILABLE and os.path.exists(credentials_path):
            self._authenticate()
        else:
            print("Drive integration disabled or running in mock mode.")

    def _authenticate(self):
        try:
            creds = service_account.Credentials.from_service_account_file(
                self.credentials_path, scopes=['https://www.googleapis.com/auth/drive']
            )
            self.service = build('drive', 'v3', credentials=creds)
            self._ensure_folder("MoodForge Outputs")
        except Exception as e:
            print(f"Drive authentication failed: {e}")

    def _ensure_folder(self, folder_name: str):
        if not self.service: return
        
        query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        results = self.service.files().list(q=query, fields="files(id, name)").execute()
        items = results.get('files', [])
        
        if not items:
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            file = self.service.files().create(body=file_metadata, fields='id').execute()
            self.folder_id = file.get('id')
            print(f"Created Drive folder: {folder_name} ({self.folder_id})")
        else:
            self.folder_id = items[0]['id']
            print(f"Found Drive folder: {folder_name} ({self.folder_id})")

    def upload_file(self, file_path: str) -> Optional[str]:
        """
        Uploads a file to Google Drive and returns the shareable link.
        """
        if not self.service or not self.folder_id:
            print("Drive service not available. returning mock link.")
            return f"https://drive.google.com/mock/{os.path.basename(file_path)}"

        try:
            file_metadata = {
                'name': os.path.basename(file_path),
                'parents': [self.folder_id]
            }
            media = MediaFileUpload(file_path, resumable=True)
            file = self.service.files().create(
                body=file_metadata, 
                media_body=media, 
                fields='id, webViewLink'
            ).execute()
            
            print(f"File uploaded: {file.get('id')}")
            return file.get('webViewLink')
            
        except Exception as e:
            print(f"Upload failed: {e}")
            return None

if __name__ == "__main__":
    drive = DriveIntegrator()
    # print(drive.upload_file("test.pdf"))
