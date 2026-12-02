CAMPUS E-LIGTAS ROLE DASHBOARDS

Included:
- dashboard.html
- university-dashboard.html
- drrm-dashboard.html
- safety-dashboard.html
- js/role-dashboard.js
- css/role-dashboard.css

INSTALL:
1. Copy the four admin dashboard HTML files into your frontend root folder.
2. Copy js/role-dashboard.js into your existing js folder.
3. Copy css/role-dashboard.css into your existing css folder.
4. Keep your existing css/style.css and assets/logo.png.
5. The frontend uses http://127.0.0.1:8000 for local development on port 5500,
   and automatically uses the current site origin when deployed with Django.
6. Ensure login stores:
   localStorage.setItem("accessToken", data.access);
   localStorage.setItem("refreshToken", data.refresh);
   localStorage.setItem("userRole", data.user.role);

IMPORTANT:
- Public account registration is disabled. Create role-specific accounts through
  Django Admin at /admin/ using an authorized staff account.
- Dashboard roles are main_admin, drrm_admin, university_admin, and safety_admin.
  Existing student/responder accounts are retained but no longer have dashboard access.
- These pages expect /api/buildings/, /api/nodes/, and /api/incidents/.
- API responses may be a JSON array or a DRF paginated object with a results array.
- The frontend only displays actual API records. Empty API responses are shown as empty.
- The map uses OpenStreetMap tiles with Leaflet, not Google Maps.
- The initial map center is an approximate USTP CDO campus area. Real building and node
  markers use the latitude/longitude fields returned by Django.
- This is frontend navigation, not security. Enforce role permissions in Django REST Framework.
- Do not expose Django SECRET_KEY or other server secrets in frontend files.

RENDER DEPLOYMENT:
1. Push this repository to GitHub.
2. In Render, choose New > Blueprint and connect this repository. Render reads
   render.yaml from the repository root and creates the Django service and database.
3. Wait for the deployment to finish, then open the service's onrender.com URL.

FIRST ADMIN WITHOUT RENDER SHELL:
1. In the web service Environment settings, temporarily add:
   ELIGTAS_BOOTSTRAP_ADMIN_USERNAME, ELIGTAS_BOOTSTRAP_ADMIN_EMAIL, and
   ELIGTAS_BOOTSTRAP_ADMIN_PASSWORD. Use a strong, unique password.
2. Set the web service start command to the startCommand in render.yaml and deploy.
   The command creates the first main_admin, or resets that same account's password.
   It will not promote a regular account or add another superuser.
3. After the deploy succeeds, remove all three bootstrap variables and redeploy.
   Do not share or commit these values.

The included Blueprint selects Render's free plans for a demo. Free web services
can sleep when idle, and free Postgres expires after 30 days. Upgrade the database
before relying on it for persistent data. Existing records in the local db.sqlite3
are not copied into the Render database automatically.
