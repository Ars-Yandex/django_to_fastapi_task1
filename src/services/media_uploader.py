import uuid
from pathlib import Path

import aiofiles
from fastapi import UploadFile

MEDIA_DIR = Path("media")

async def save_file(file: UploadFile) -> str:
    MEDIA_DIR.mkdir(exist_ok=True)
    file_ext = file.filename.split('.')[-1]
    unique_name = f"{uuid.uuid4()}.{file_ext}"
    file_path = MEDIA_DIR / unique_name
    
    async with aiofiles.open(file_path, 'wb') as out_file:
        content = await file.read()
        await out_file.write(content)
        
    return f"/media/{unique_name}"
