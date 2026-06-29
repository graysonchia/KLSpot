from math import atan2, cos, radians, sin, sqrt
from uuid import UUID
from fastapi import APIRouter,Depends,HTTPException,Query
from sqlalchemy import and_,func,or_,select
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from auth import current_user,optional_user
from models import Review,SavedSpot,Spot,Upvote,User
from schemas import SpotCreate,SpotDetail,SpotResponse,SpotUpdate

router=APIRouter(prefix="/spots",tags=["spots"])
rating_avg=select(func.coalesce(func.avg(Review.rating),0)).where(Review.spot_id==Spot.id).correlate(Spot).scalar_subquery()
review_count=select(func.count(Review.id)).where(Review.spot_id==Spot.id).correlate(Spot).scalar_subquery()

def calculate_distance_meters(lat1,lng1,lat2,lng2):
    radius=6371000.0
    phi1=radians(lat1);phi2=radians(lat2)
    delta_phi=radians(lat2-lat1);delta_lambda=radians(lng2-lng1)
    a=sin(delta_phi/2)**2+cos(phi1)*cos(phi2)*sin(delta_lambda/2)**2
    c=2*atan2(sqrt(a),sqrt(1-a))
    return radius*c

def response(spot,lat,lng,avg,count,distance=None):
    return {"id":spot.id,"user_id":spot.user_id,"name":spot.name,"description":spot.description,"category":spot.category,"address":spot.address,"latitude":float(lat),"longitude":float(lng),"cover_image_url":spot.cover_image_url,"image_urls":spot.image_urls or [],"upvotes":spot.upvotes,"is_verified":spot.is_verified,"created_at":spot.created_at,"distance_meters":float(distance) if distance is not None else None,"avg_rating":round(float(avg or 0),1),"review_count":count}
def base_columns():return [Spot,rating_avg,review_count]

@router.get("/nearby",response_model=list[SpotResponse])
async def nearby(lat:float,lng:float,radius_km:float=Query(2,gt=0,le=50),db:AsyncSession=Depends(get_db)):
    rows=(await db.execute(select(*base_columns()).order_by(Spot.created_at.desc()))).all()
    nearby=[]
    for spot,avg,count in rows:
        distance=calculate_distance_meters(lat,lng,spot.latitude,spot.longitude)
        if distance<=radius_km*1000:nearby.append((spot,avg,count,distance))
    nearby=sorted(nearby,key=lambda item:item[3])[:10]
    return [response(spot,spot.latitude,spot.longitude,avg,count,distance) for spot,avg,count,distance in nearby]

@router.get("",response_model=list[SpotResponse])
async def list_spots(lat:float|None=None,lng:float|None=None,radius_km:float=Query(10,gt=0,le=100),category:str|None=None,search:str|None=None,limit:int=Query(50,ge=1,le=100),db:AsyncSession=Depends(get_db)):
    filters=[]
    if category:filters.append(Spot.category==category)
    if search:
        term=f"%{search.strip()}%";filters.append(or_(Spot.name.ilike(term),Spot.description.ilike(term),Spot.address.ilike(term)))
    rows=(await db.execute(select(*base_columns()).where(*filters).order_by(Spot.created_at.desc()))).all()
    if lat is not None and lng is not None:
        rows=[(spot,avg,count,calculate_distance_meters(lat,lng,spot.latitude,spot.longitude)) for spot,avg,count in rows]
        rows=sorted(rows,key=lambda item:item[3])
        rows=[(spot,avg,count) for spot,avg,count,_ in rows[:limit]]
    else:
        rows=rows[:limit]
    return [response(spot,spot.latitude,spot.longitude,avg,count,distance if lat is not None and lng is not None else None) for spot,avg,count,*distance in rows]

@router.get("/{spot_id}",response_model=SpotDetail)
async def get_spot(spot_id:UUID,db:AsyncSession=Depends(get_db),user:User|None=Depends(optional_user)):
    row=(await db.execute(select(*base_columns()).where(Spot.id==spot_id))).first()
    if not row:raise HTTPException(404,"Spot not found")
    spot,avg,count=row
    result=response(spot,spot.latitude,spot.longitude,avg,count)
    reviews=(await db.execute(select(Review,User.username,User.avatar_url).join(User,Review.user_id==User.id).where(Review.spot_id==spot_id).order_by(Review.created_at.desc()))).all()
    result["reviews"]=[{"id":r.id,"spot_id":r.spot_id,"user_id":r.user_id,"username":username,"avatar_url":avatar,"rating":r.rating,"content":r.content,"created_at":r.created_at} for r,username,avatar in reviews]
    result["upvoted_by_user"]=bool(user and await db.scalar(select(Upvote.id).where(and_(Upvote.user_id==user.id,Upvote.spot_id==spot_id))))
    result["saved_by_user"]=bool(user and await db.scalar(select(SavedSpot.id).where(and_(SavedSpot.user_id==user.id,SavedSpot.spot_id==spot_id))))
    return result

@router.post("",response_model=SpotResponse,status_code=201)
async def create_spot(data:SpotCreate,db:AsyncSession=Depends(get_db),user:User=Depends(current_user)):
    spot=Spot(user_id=user.id,name=data.name,description=data.description,category=data.category,address=data.address,latitude=data.latitude,longitude=data.longitude,cover_image_url=data.cover_image_url,image_urls=[])
    db.add(spot);await db.commit();await db.refresh(spot)
    return response(spot,data.latitude,data.longitude,0,0)

@router.put("/{spot_id}",response_model=SpotResponse)
async def update_spot(spot_id:UUID,data:SpotUpdate,db:AsyncSession=Depends(get_db),user:User=Depends(current_user)):
    spot=await db.get(Spot,spot_id)
    if not spot:raise HTTPException(404,"Spot not found")
    if spot.user_id!=user.id:raise HTTPException(403,"Only the owner can edit this spot")
    values=data.model_dump(exclude_unset=True);lat=values.pop("latitude",None);lng=values.pop("longitude",None)
    for key,value in values.items():setattr(spot,key,value)
    if lat is not None:spot.latitude=lat
    if lng is not None:spot.longitude=lng
    await db.commit();return await get_spot(spot_id,db,user)

@router.delete("/{spot_id}",status_code=204)
async def delete_spot(spot_id:UUID,db:AsyncSession=Depends(get_db),user:User=Depends(current_user)):
    spot=await db.get(Spot,spot_id)
    if not spot:raise HTTPException(404,"Spot not found")
    if spot.user_id!=user.id:raise HTTPException(403,"Only the owner can delete this spot")
    await db.delete(spot);await db.commit()

@router.post("/{spot_id}/upvote")
async def toggle_upvote(spot_id:UUID,db:AsyncSession=Depends(get_db),user:User=Depends(current_user)):
    spot=await db.get(Spot,spot_id)
    if not spot:raise HTTPException(404,"Spot not found")
    vote=await db.scalar(select(Upvote).where(and_(Upvote.user_id==user.id,Upvote.spot_id==spot_id)))
    if vote:await db.delete(vote);spot.upvotes=max(0,spot.upvotes-1);upvoted=False
    else:db.add(Upvote(user_id=user.id,spot_id=spot_id));spot.upvotes+=1;upvoted=True
    await db.commit();return {"upvoted":upvoted,"count":spot.upvotes}

@router.post("/{spot_id}/save")
async def toggle_save(spot_id:UUID,db:AsyncSession=Depends(get_db),user:User=Depends(current_user)):
    if not await db.get(Spot,spot_id):raise HTTPException(404,"Spot not found")
    saved=await db.scalar(select(SavedSpot).where(and_(SavedSpot.user_id==user.id,SavedSpot.spot_id==spot_id)))
    if saved:await db.delete(saved);state=False
    else:db.add(SavedSpot(user_id=user.id,spot_id=spot_id));state=True
    await db.commit();return {"saved":state}
