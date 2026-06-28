import asyncio
from sqlalchemy import select
from geoalchemy2.elements import WKTElement
from database import SessionLocal
from models import Category,Spot,User

SPOTS=[
("Butter + Beans","A calm neighbourhood café with generous tables and consistently good coffee. It is a comfortable weekday base for reading or focused work.","study","Bangsar, Kuala Lumpur",3.1301,101.6728),
("Zhongshan Building Rooftop","A creative hub rooftop with a soft view over old Kuala Lumpur. Come near golden hour and explore the independent studios downstairs.","viewpoint","Jalan Kampung Attap, Kuala Lumpur",3.1399,101.6971),
("Bukit Nanas Forest Reserve","One of the city’s last pockets of original rainforest, tucked beside the skyline. The canopy walk is a quick green reset in central KL.","nature","KL Forest Eco Park, Jalan Puncak",3.1525,101.7033),
("Lorong Panggung Murals","A heritage lane filled with layered murals and restored shophouses. Early mornings offer the best light and a quieter walk.","street_art","Lorong Panggung, Chinatown",3.1441,101.6976),
("The Hive Café","A friendly café and coworking hideout with plenty of natural light. It is especially calm outside the lunch rush.","study","Bangsar South, Kuala Lumpur",3.1087,101.6644),
("Kepong Metropolitan Park","A broad lakeside park loved by kite flyers and evening runners. The open sunset views make the journey north worthwhile.","nature","Jalan Lingkaran Tengah 2, Kepong",3.2180,101.6350),
("Batu Caves Upper Viewpoint","Beyond the famous steps is a striking view across the northern city. Arrive early to avoid the heat and crowds.","viewpoint","Batu Caves, Gombak",3.2379,101.6840),
("Jalan Alor After Dark","A loud, smoky and delicious supper street at the heart of Bukit Bintang. Follow the charcoal scent and order something unfamiliar.","food_drink","Jalan Alor, Bukit Bintang",3.1456,101.7100),
("Canopy Café FRIM","A leafy café stop near the forest trails with an easygoing pace. It is a lovely place to read after a morning walk.","study","FRIM, Kepong",3.2290,101.6370),
("Indie ANZ","A tiny independent creative space tucked into an Ampang neighbourhood. Its rotating events reward people who enjoy finding things off the usual circuit.","hidden_gem","Ampang, Selangor",3.1580,101.7430),
("RexKL Reading Room","Books, brutalist bones and excellent people-watching fill this revived cinema. The upper levels have several good nooks for a long study session.","study","80 Jalan Sultan, Kuala Lumpur",3.1433,101.6989),
("ICC Pudu Breakfast Hall","A bustling local food court where classic breakfast stalls gather under one roof. Go early, share a table and try more than one dish.","food_drink","Jalan Kijang, Pudu",3.1348,101.7132),
("APW Courtyard","A former printing works transformed into a leafy creative compound. It is ideal for slow brunches and browsing small local businesses.","hidden_gem","Jalan Riong, Bangsar",3.1247,101.6745),
("Taman Tugu Nursery Trail","Shaded forest loops with good wayfinding and pockets of deep quiet. It is an easy nature break close to the city centre.","nature","Persiaran Sultan Salahuddin",3.1549,101.6825),
("Kwai Chai Hong","A lovingly restored alley that tells stories of old Chinatown through murals. Visit on a weekday evening when its lanterns begin to glow.","street_art","Lorong Panggung, Chinatown",3.1428,101.6961),
("Jalan Kamunting Backlane","A compact open-air gallery hidden between cafés and old shop lots. New details appear every time you slow down and look up.","street_art","Jalan Kamunting, Chow Kit",3.1563,101.7001),
("Yut Kee Kopitiam","A storied kopitiam serving Hainanese favourites since 1928. Expect a queue, quick service and a dining room full of local rhythm.","food_drink","Jalan Kamunting, Chow Kit",3.1561,101.6995),
("Mansion Tea Stall","A no-frills breakfast institution known for roti banjir and strong tea. The early crowd is busy, warm and unmistakably KL.","food_drink","Jalan Masjid India",3.1550,101.6968),
("Pudu Ulu Community Garden","A small neighbourhood garden hidden beside a larger urban park. Volunteers have turned it into a gentle pocket of colour and calm.","hidden_gem","Taman Pudu Ulu, Cheras",3.1141,101.7297),
("Taman Paramount Nasi Lemak","A late-night neighbourhood favourite with fragrant rice and crisp fried chicken. Join the pavement queue and eat while everything is hot.","food_drink","Jalan 20/7, Petaling Jaya",3.1032,101.6221),
]
async def seed():
    async with SessionLocal() as db:
        user=await db.scalar(select(User).where(User.email=="explorer@klspot.my"))
        if not user:
            user=User(email="explorer@klspot.my",username="klspotlocal",display_name="KLSpot Local",bio="Collecting good corners of the Klang Valley.");db.add(user);await db.flush()
        existing=set((await db.scalars(select(Spot.name))).all());created=0
        for name,description,category,address,lat,lng in SPOTS:
            if name in existing:continue
            db.add(Spot(user_id=user.id,name=name,description=description,category=Category(category),address=address,location=WKTElement(f"POINT({lng} {lat})",srid=4326),cover_image_url=None,image_urls=[],upvotes=0));created+=1
        await db.commit();print(f"Seed complete: {created} spots added ({len(SPOTS)-created} already existed).")
if __name__=="__main__":asyncio.run(seed())
