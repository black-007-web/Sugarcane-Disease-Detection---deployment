# Sugarcane-Disease-Detection---deployment

The project is split into a static Vercel frontend and a Flask API for Railway.
Training notebooks, datasets, and reports are not included in this repository.

## Deploy the backend to Railway

1. Create a Railway service from this repository and set its **Root Directory**
   to `backend`.
2. The service uses Python 3.11, installs `requirements.txt`, and starts through
   `Procfile`. The model files and class metadata are in `backend/saved_model`.
3. After the service is deployed, copy its public URL (for example,
   `https://your-service.up.railway.app`).
4. Set the Railway variable `CORS_ORIGINS` to the exact Vercel origin, such as
   `https://your-project.vercel.app`. Add additional comma-separated origins
   only if needed.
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
Set the Railway `CORS_ORIGINS` value to the exact origin serving the frontend,
including any custom domain.

## Local development

Install `backend/requirements.txt`, start the API from `backend` with
`python app.py`, and serve the `frontend` directory with a static file server on
port 3000 or 5500. The frontend uses `http://127.0.0.1:5000` automatically for
localhost. Upload files are stored under `backend/uploads`; they are excluded
from version control.

The API host's local filesystem is used for uploaded prediction images. On
ephemeral hosting, those image URLs may stop working after the service restarts.
