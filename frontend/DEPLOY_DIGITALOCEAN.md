# Deploy the frontend to DigitalOcean App Platform

This Vite/React app builds to static files. App Platform serves those files and
uses `index.html` as the fallback for React Router routes.

1. Replace `YOUR_GITHUB_USERNAME/FakeLENS` and `YOUR_API_DOMAIN` in
   `do-app.yaml` with the GitHub repository and the domain pointed at the backend
   Droplet.
2. Push the repository to GitHub.
3. In DigitalOcean, create an App from the repository and provide
   `frontend/do-app.yaml` as the app spec (or configure the same values in the
   control panel).
4. Deploy. The `VITE_*` values are build-time settings, so redeploy after
   changing the API URL.

The backend must allow the deployed frontend origin in `CORS_ALLOWED_ORIGINS`.
