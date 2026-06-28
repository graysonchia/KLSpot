from uuid import UUID
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from auth import current_user
from database import get_db
from models import Review,Spot,User
from schemas import ReviewCreate,ReviewResponse
router=APIRouter(prefix="/reviews",tags=["reviews"])
def out(r,user):return {"id":r.id,"spot_id":r.spot_id,"user_id":r.user_id,"username":user.username,"avatar_url":user.avatar_url,"rating":r.rating,"content":r.content,"created_at":r.created_at}
@router.post("",response_model=ReviewResponse,status_code=201)
async def create_review(data:ReviewCreate,db:AsyncSession=Depends(get_db),user:User=Depends(current_user)):
    if not await db.get(Spot,data.spot_id):raise HTTPException(404,"Spot not found")
    review=Review(**data.model_dump(),user_id=user.id);db.add(review);await db.commit();await db.refresh(review);return out(review,user)
@router.get("/spot/{spot_id}",response_model=list[ReviewResponse])
async def spot_reviews(spot_id:UUID,db:AsyncSession=Depends(get_db)):
    rows=(await db.execute(select(Review,User).join(User).where(Review.spot_id==spot_id).order_by(Review.created_at.desc()))).all();return [out(r,u) for r,u in rows]
