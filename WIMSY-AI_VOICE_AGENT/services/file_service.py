import os


class FileService:
    def __init__(self):
        self.upload_directory = "public"
        self._ensure_upload_directory()

    def _ensure_upload_directory(self):
        """Ensure the upload directory exists"""
        if not os.path.exists(self.upload_directory):
            os.makedirs(self.upload_directory)

    def save_file(self, filename: str, file_content: bytes):
        """Save file to upload directory"""
        file_path = os.path.join(self.upload_directory, filename)
        with open(file_path, "wb") as f:
            f.write(file_content)
        return file_path
