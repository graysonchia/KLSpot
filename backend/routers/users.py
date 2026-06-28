from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import func,select
from sqlalchemy.ext.asyncio import AsyncSession
from auth import current_user
from database import get_db
from models import Review,SavedSpot,Spot,User
from schemas import UserResponse,UserUpdate
router=APIRouter(prefix="/users",tags=["users"])
@router.get("/me")
async def me(db:AsyncSession=Depends(get_db),user:User=Depends(current_user)):
    spots=await db.scalar(select(func.count(Spot.id)).where(Spot.user_id==user.id));reviews=await db.scalar(select(func.count(Review.id)).where(Review.user_id==user.id));upvotes=await db.scalar(select(func.coalesce(func.sum(Spot.upvotes),0)).where(Spot.user_id==user.id))
    return {"id":user.id,"email":user.email,"username":user.username,"display_name":user.display_name,"avatar_url":user.avatar_url,"bio":user.bio,"created_at":user.created_at,"stats":{"spots":spots,"reviews":reviews,"upvotes_received":upvotes}}
@router.put("/me",response_model=UserResponse)
async def update_me(data:UserUpdate,db:AsyncSession=Depends(get_db),user:User=Depends(current_user)):
    for key,value in data.model_dump(exclude_unset=True).items():setattr(user,key,value)
    await db.commit();await db.refresh(user);return user
@router.get("/{username}")
async def public_profile(username:str,db:AsyncSession=Depends(get_db)):
    user=await db.scalar(select(User).where(User.username==username))
    if not user:raise HTTPException(404,"User not found")
    spots=(await db.execute(select(Spot,func.ST_Y(Spot.location),func.ST_X(Spot.location)).where(Spot.user_id==user.id).order_by(Spot.created_at.desc()))).all()
    return {"id":user.id,"username":user.username,"display_name":user.display_name,"avatar_url":user.avatar_url,"bio":user.bio,"created_at":user.created_at,"spots":[{"id":s.id,"name":s.name,"category":s.category,"address":s.address,"latitude":lat,"longitude":lng,"cover_image_url":s.cover_image_url,"upvotes":s.upvotes,"created_at":s.created_at} for s,lat,lng in spots]}
