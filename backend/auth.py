import base64,json
from uuid import UUID
from fastapi import Depends,Header,HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database import get_db
from models import User

def _jwt_sub(token:str)->str|None:
    try:
        payload=token.split(".")[1];payload += "="*(-len(payload)%4)
        return json.loads(base64.urlsafe_b64decode(payload)).get("sub")
    except Exception: return None
async def optional_user(authorization:str|None=Header(None),x_user_id:str|None=Header(None),db:AsyncSession=Depends(get_db)):
    raw=x_user_id or (_jwt_sub(authorization[7:]) if authorization and authorization.startswith("Bearer ") else None)
    if not raw:return None
    try:user_id=UUID(raw)
    except ValueError:return None
    return await db.scalar(select(User).where(User.id==user_id)) if db else None
async def current_user(authorization:str|None=Header(None),x_user_id:str|None=Header(None),db:AsyncSession=Depends(get_db)):
    user=await optional_user(authorization,x_user_id,db)
    if not user:raise HTTPException(401,"Authentication required")
    return user
