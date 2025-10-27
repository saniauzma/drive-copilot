from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import io
from googleapiclient.http import MediaIoBaseDownload
import fitz  # PyMuPDF
from http.client import IncompleteRead
import time

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]


def authenticate():
    flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
    creds = flow.run_local_server(port=8080)
    service = build("drive", "v3", credentials=creds)
    return service


def list_files(service):
    results = (
        service.files().list(pageSize=10, fields="files(id, name, mimeType)").execute()
    )
    items = results.get("files", [])
    return items


def list_folders(service, parent_id=None):
    query = "mimeType='application/vnd.google-apps.folder' and trashed=false"
    if parent_id:
        query += f" and '{parent_id}' in parents"

    try:
        results = service.files().list(q=query, fields="files(id, name)").execute()
        return results.get("files", [])
    except IncompleteRead:
        time.sleep(1)
        try:
            results = service.files().list(q=query, fields="files(id, name)").execute()
            return results.get("files", [])
        except Exception as e:
            print(f"⚠️ Could not list folders: {e}")
            return []


def list_files_in_folder(service, folder_id):
    query = f"'{folder_id}' in parents and trashed=false"
    results = (
        service.files().list(q=query, fields="files(id, name, mimeType)").execute()
    )
    return results.get("files", [])


def extract_text_from_pdf(service, file_id):
    """Download and extract text from a PDF."""
    request = service.files().get_media(fileId=file_id)
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    fh.seek(0)
    text = ""
    with fitz.open(stream=fh, filetype="pdf") as doc:
        for page in doc:
            text += page.get_text()
    return text


def extract_text_from_doc(service, file_id, mime_type):
    """
    Extract text differently for Google Docs vs Other Docs.
    """
    fh = io.BytesIO()
    if mime_type == "application/vnd.google-apps.document":
        # ✅ Google Docs → use export_media
        request = service.files().export_media(fileId=file_id, mimeType="text/plain")
    else:
        # ✅ Non-Google (e.g., Word, txt) → use get_media
        request = service.files().get_media(fileId=file_id)

    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()

    fh.seek(0)
    try:
        text = fh.read().decode("utf-8")
    except UnicodeDecodeError:
        text = fh.read().decode("latin-1", errors="ignore")
    return text


def extract_text_auto(service, file_obj):
    """
    Unified interface to extract text from any Drive file.
    """
    file_id = file_obj["id"]
    mime_type = file_obj["mimeType"]

    if mime_type == "application/pdf":
        return extract_text_from_pdf(service, file_id)
    elif "document" in mime_type or "word" in mime_type or "text" in mime_type:
        return extract_text_from_doc(service, file_id, mime_type)
    else:
        raise ValueError(f"Unsupported file type: {mime_type}")
