# KLSpot

A community-driven geospatial guide to hidden gems around Kuala Lumpur and the Klang Valley. The frontend includes a demo-data fallback, so it can be explored before the API and Mapbox credentials are configured.

## Run locally

Copy `.env.local.example` to `.env.local` and `backend/.env.example` to `backend/.env`, then fill in your Mapbox and Supabase credentials.

```powershell
cd backend
alembic upgrade head
python seed.py
uvicorn main:app --reload --port 8007
```

In a second terminal:

```powershell
cd klspot
npm run dev
```

Visit http://localhost:3000. API documentation is available at http://localhost:8007/docs.
