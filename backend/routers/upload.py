import os,uuid
from fastapi import APIRouter,File,HTTPException,UploadFile
router=APIRouter(prefix="/upload",tags=["upload"])
ALLOWED={"image/jpeg":"jpg","image/png":"png","image/webp":"webp"};MAX_SIZE=5*1024*1024
@router.post("/image")
async def upload_image(file:UploadFile=File(...)):
    if file.content_type not in ALLOWED:raise HTTPException(415,"Only JPEG, PNG and WebP images are accepted")
    data=await file.read(MAX_SIZE+1)
    if len(data)>MAX_SIZE:raise HTTPException(413,"Image must be 5 MB or smaller")
    url,key,bucket=os.getenv("SUPABASE_URL"),os.getenv("SUPABASE_SERVICE_KEY"),os.getenv("STORAGE_BUCKET","klspot-images")
    if not url or not key:raise HTTPException(503,"Supabase Storage is not configured")
    try:from supabase import create_client
    except ImportError as exc:raise HTTPException(503,"Install backend requirements to enable uploads") from exc
    client=create_client(url,key);path=f"spots/{uuid.uuid4()}.{ALLOWED[file.content_type]}"
    try:client.storage.from_(bucket).upload(path,data,{"content-type":file.content_type,"upsert":"false"})
    except Exception as exc:raise HTTPException(502,f"Storage upload failed: {exc}") from exc
    return {"url":client.storage.from_(bucket).get_public_url(path)}
