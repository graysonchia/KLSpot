import enum,uuid
from datetime import datetime,timezone
from sqlalchemy import Boolean,DateTime,Enum,Float,ForeignKey,Integer,String,Text,UniqueConstraint
from sqlalchemy.dialects.postgresql import ARRAY,UUID
from sqlalchemy.orm import Mapped,mapped_column,relationship
from database import Base

def now(): return datetime.now(timezone.utc)
class Category(str,enum.Enum):
    food_drink="food_drink";study="study";nature="nature";street_art="street_art";hidden_gem="hidden_gem";viewpoint="viewpoint";market="market"
class User(Base):
    __tablename__="users"
    id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4)
    email:Mapped[str]=mapped_column(String,unique=True,index=True);username:Mapped[str]=mapped_column(String,unique=True,index=True)
    display_name:Mapped[str]=mapped_column(String);avatar_url:Mapped[str|None]=mapped_column(String,nullable=True);bio:Mapped[str|None]=mapped_column(Text,nullable=True);created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    spots:Mapped[list["Spot"]]=relationship(back_populates="user",cascade="all, delete-orphan")
class Spot(Base):
    __tablename__="spots"
    id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4);user_id:Mapped[uuid.UUID]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    name:Mapped[str]=mapped_column(String(120));description:Mapped[str]=mapped_column(Text);category:Mapped[Category]=mapped_column(Enum(Category,name="spot_category"));address:Mapped[str]=mapped_column(String)
    latitude:Mapped[float]=mapped_column(Float,nullable=False);longitude:Mapped[float]=mapped_column(Float,nullable=False);cover_image_url:Mapped[str|None]=mapped_column(String,nullable=True);image_urls:Mapped[list[str]]=mapped_column(ARRAY(String),default=list)
    upvotes:Mapped[int]=mapped_column(Integer,default=0);is_verified:Mapped[bool]=mapped_column(Boolean,default=False);created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
    user:Mapped[User]=relationship(back_populates="spots");reviews:Mapped[list["Review"]]=relationship(back_populates="spot",cascade="all, delete-orphan")
class Review(Base):
    __tablename__="reviews"
    id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4);spot_id:Mapped[uuid.UUID]=mapped_column(ForeignKey("spots.id",ondelete="CASCADE"),index=True);user_id:Mapped[uuid.UUID]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"),index=True)
    rating:Mapped[int]=mapped_column(Integer);content:Mapped[str]=mapped_column(Text);created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now);spot:Mapped[Spot]=relationship(back_populates="reviews");user:Mapped[User]=relationship()
class SavedSpot(Base):
    __tablename__="saved_spots";__table_args__=(UniqueConstraint("user_id","spot_id"),)
    id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4);user_id:Mapped[uuid.UUID]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"));spot_id:Mapped[uuid.UUID]=mapped_column(ForeignKey("spots.id",ondelete="CASCADE"));created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True),default=now)
class Upvote(Base):
    __tablename__="upvotes";__table_args__=(UniqueConstraint("user_id","spot_id"),)
    id:Mapped[uuid.UUID]=mapped_column(UUID(as_uuid=True),primary_key=True,default=uuid.uuid4);user_id:Mapped[uuid.UUID]=mapped_column(ForeignKey("users.id",ondelete="CASCADE"));spot_id:Mapped[uuid.UUID]=mapped_column(ForeignKey("spots.id",ondelete="CASCADE"))
