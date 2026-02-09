from PIL import Image
from io import BytesIO
from fastapi import UploadFile
import logging

logger = logging.getLogger(__name__)

class FileSanitizer:
    
    @staticmethod
    def sanitize_image(file_content: bytes) -> bytes:
        """
        Removes EXIF metadata from images.
        """
        try:
            image = Image.open(BytesIO(file_content))
            
            # Create a new image without metadata
            data = list(image.getdata())
            image_without_exif = Image.new(image.mode, image.size)
            image_without_exif.putdata(data)
            
            output = BytesIO()
            image_without_exif.save(output, format=image.format)
            return output.getvalue()
            
        except Exception as e:
            logger.warning(f"Failed to sanitize image metadata: {e}")
            return file_content # Return original if processing fails (fail-open or fail-close?)
            # For security, we might want to reject, but for now we return original with warning.
