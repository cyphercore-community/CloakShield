# CloakShield Frontend

Protect personal info in images and audio before sharing online.

## Tech Stack
- React + Vite + Tailwind CSS
- FastAPI backend (external)

## Setup
1. `cp .env.example .env`
2. Set `VITE_API_URL` to your backend URL
3. `npm install`
4. `npm run dev`

## API Endpoints
- `GET /health`
- `POST /api/protect-image` (form-data: file, remove_metadata, blur_sensitive, ai_protection)
- `POST /api/protect-audio` (form-data: file)

## Deploy
Push to GitHub → Import on Vercel → Add `VITE_API_URL` env var → Deploy.
