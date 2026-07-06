from fastapi import APIRouter, UploadFile, File, HTTPException, status
import os
import aiofiles

# ------------------------
# Router
# ------------------------
router = APIRouter(
    prefix="/upload",
    tags=["Upload"]
)

# ------------------------
# Upload directory
# ------------------------
UPLOAD_DIR = "uploaded_files"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ------------------------
# Upload endpoint
# ------------------------
@router.post("/", summary="Upload a case file")
async def upload_case(file: UploadFile = File(...)):
    # Ensure filename is safe
    filename = file.filename
    file_path = os.path.join(UPLOAD_DIR, filename)

    # Handle duplicate filenames
    counter = 1
    base, ext = os.path.splitext(filename)
    while os.path.exists(file_path):
        filename = f"{base}_{counter}{ext}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        counter += 1

    # Save file asynchronously
    try:
        async with aiofiles.open(file_path, "wb") as out_file:
            content = await file.read()
            await out_file.write(content)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload file: {str(e)}"
        )

    return {
        "message": "File uploaded successfully",
        "file_name": filename,
        "file_path": file_path  # can be relative path for frontend
    }
