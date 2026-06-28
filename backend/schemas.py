from datetime import datetime
from uuid import UUID
from pydantic import BaseModel,ConfigDict,Field
from models import Category
class SpotCreate(BaseModel):
    name:str=Field(min_length=2,max_length=120);description:str=Field(min_length=10);category:Category;address:str;latitude:float=Field(ge=-90,le=90);longitude:float=Field(ge=-180,le=180);cover_image_url:str|None=None
class SpotUpdate(BaseModel):
    name:str|None=Field(None,min_length=2,max_length=120);description:str|None=None;category:Category|None=None;address:str|None=None;latitude:float|None=Field(None,ge=-90,le=90);longitude:float|None=Field(None,ge=-180,le=180);cover_image_url:str|None=None
class ReviewCreate(BaseModel): spot_id:UUID;rating:int=Field(ge=1,le=5);content:str=Field(min_length=2,max_length=2000)
class ReviewResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True);id:UUID;spot_id:UUID;user_id:UUID;username:str;avatar_url:str|None;rating:int;content:str;created_at:datetime
class SpotResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True);id:UUID;user_id:UUID;name:str;description:str;category:Category;address:str;latitude:float;longitude:float;cover_image_url:str|None;image_urls:list[str];upvotes:int;is_verified:bool;created_at:datetime;distance_meters:float|None=None;avg_rating:float=0;review_count:int=0
class SpotDetail(SpotResponse): reviews:list[ReviewResponse]=[];upvoted_by_user:bool=False;saved_by_user:bool=False
class UserUpdate(BaseModel): display_name:str|None=None;bio:str|None=None;avatar_url:str|None=None
class UserResponse(BaseModel):
    model_config=ConfigDict(from_attributes=True);id:UUID;email:str;username:str;display_name:str;avatar_url:str|None;bio:str|None;created_at:datetime
class PublicProfile(UserResponse): spots:list[SpotResponse]=[]
