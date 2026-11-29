# Sugarcane-Disease-Detection---deployment

The project is split into a static Vercel frontend and a Flask API for Railway.
Training notebooks, datasets, and reports are not included in this repository.

## Deploy the backend to Railway

1. Create a Railway service from this repository and set its **Root Directory**
   to `backend`.
2. The service uses Python 3.11, installs `requirements.txt`, and starts through
   `Procfile`. Its 180-second Gunicorn timeout allows the combined prediction
   route to finish running all three models. The model files and class metadata
   are in `backend/saved_model`.
3. After the service is deployed, copy its public URL (for example,
   `https://your-service.up.railway.app`).
4. The production Vercel origin is included in the backend CORS allowlist.
   Set Railway's optional `CORS_ORIGINS` variable to add comma-separated
   development or preview origins.
5. Confirm `https://your-service.up.railway.app/api/health` returns JSON with
   `"status": "ok"`.

## Deploy the frontend to Vercel

1. Import the same repository into Vercel and set **Root Directory** to
   `frontend`.
2. `frontend/js/api-config.js` is configured for the production Railway service.
   Update `window.API_BASE_URL` there if you change backend services, then
   redeploy the frontend.
3. The included `vercel.json` maps `/about`, `/compare`, `/predict-all`,
   `/predict-individual`, and `/result` to their static HTML pages.

The browser sends predictions and benchmarks to the Railway `/api/...` routes.
The backend allows only the configured production Vercel origin and local
development origins by default. Add any custom frontend domains to
`CORS_ORIGINS`; do not use `*`.

## Local development

Install `backend/requirements.txt`, start the API from `backend` with
`python app.py`, and serve the `frontend` directory with a static file server on
port 3000 or 5500. The frontend uses `http://127.0.0.1:5000` automatically for
localhost. Upload files are stored under `backend/uploads`; they are excluded
from version control.

The API host's local filesystem is used for uploaded prediction images. On
ephemeral hosting, those image URLs may stop working after the service restarts.
