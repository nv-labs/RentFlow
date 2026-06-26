# RentFlow (BMAD-style, Python-first)

This project provides a Python-first website inspired by modern rental onboarding platforms.

## Important note

This implementation is **not a direct copy** of any proprietary brand assets, code, or media.
It recreates a similar layout pattern and user flow with original content and styling.

## Tech stack

- Python 3.10+
- Flask
- Jinja templates
- CSS + a tiny JavaScript helper

## BMAD structure used here

- **Build**: runnable Flask application with modular sections
- **More**: multiple routes (home, tenant, landlord, pricing)
- **Architect**: content-driven architecture from Python data models
- **Dreams**: ready to extend for production deployment

## Run locally (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Then open: <http://127.0.0.1:5000>

## Enable real Google login

1. Create OAuth credentials in Google Cloud Console:
	1. Open APIs & Services > Credentials.
	2. Create an OAuth 2.0 Client ID (Web application).
	3. Add this Authorized redirect URI:
		- `http://127.0.0.1:5000/auth/google/callback`

2. Create a local `.env` file in the project root (you can copy `.env.example`) and set:

```env
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
```

Alternative in PowerShell (current terminal only):

```powershell
$env:GOOGLE_CLIENT_ID="your-google-client-id"
$env:GOOGLE_CLIENT_SECRET="your-google-client-secret"
```

3. Start the app and use "Continue with Google" on the tenant auth page.

### Public website behavior (important)

- `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are backend app credentials, not per-user credentials.
- Configure them once on your server, then all users can sign in with their own Google accounts.
- Do not ask public users to enter these values.

## Enable real Tink bank connection

1. Create a Tink app and copy your client credentials.
2. Add this redirect URI in your Tink app settings:
	- `http://127.0.0.1:5000/tenant/connect-bank/callback`
3. Add these values to your local `.env`:

```env
TINK_CLIENT_ID=your-tink-client-id
TINK_CLIENT_SECRET=your-tink-client-secret
TINK_MARKET=BE
```

4. Open tenant dashboard and click "Connect my bank".

### Public website behavior (important)

- `TINK_CLIENT_ID` and `TINK_CLIENT_SECRET` belong to your application backend, not to individual users.
- Set them once on the server and all users can connect their own bank accounts through your app.
- Do not ask public users to enter these secrets.

Optional local demo mode only:

```env
ENABLE_RUNTIME_TINK_SETUP=1
```

When this flag is enabled, the app can accept runtime Tink credentials in UI for testing. Leave it disabled in production.

## Deploy online later

Use any Python host (Render, Railway, Azure App Service, VPS + Nginx).

Typical production command:

```powershell
gunicorn app:app
```

If hosting on Windows/IIS, you can run Flask via `waitress` instead.

## Customize

- Update all text and section config in `bmad_site/content.py`
- Change styling in `static/css/styles.css`
- Add real pages in `templates/`
