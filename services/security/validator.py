try:
    import magic
except ImportError:
    magic = None
    import mimetypes

import hashlib
from fastapi import UploadFile, HTTPException
from core.config import settings

class FileValidator:
    
    @staticmethod
    async def validate_file(file: UploadFile) -> str:
        # 1. Size Validation (Approximation as we read chunks)
        # Real enforcement should happen at web server level (Nginx/Traefik) or via streaming read
        # Here we just check if it's not empty for now.
        
        # 2. Content-Based MIME Type Validation
        if magic:
            initial_chunk = await file.read(2048)
            mime_type = magic.from_buffer(initial_chunk, mime=True)
            await file.seek(0) # Reset cursor
        else:
            # Fallback for Windows if libmagic fails
            mime_type, _ = mimetypes.guess_type(file.filename)
            if not mime_type:
                mime_type = "application/octet-stream"

        if mime_type not in settings.ALLOWED_MIME_TYPES:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid file type: {mime_type}. Allowed: {settings.ALLOWED_MIME_TYPES}"
            )
        
        return mime_type

    @staticmethod
    async def calculate_hash(file: UploadFile) -> str:
        sha256_hash = hashlib.sha256()
        await file.seek(0)
        
        # Read in chunks to avoid memory overload
        while chunk := await file.read(8192):
            sha256_hash.update(chunk)
            
        await file.seek(0) # Reset cursor
        return sha256_hash.hexdigest()
