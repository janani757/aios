# AIOS Security Upgrade

## Install

### Easiest method

1. Extract this package into the project root so `aios_security_upgrade` sits beside `backend` and `frontend`.
2. Open PowerShell in `C:\Users\KATHIR\autonomous-enterprise-aios`.
3. Run `Set-ExecutionPolicy -Scope Process Bypass` and then `./install_security_upgrade.ps1`.
4. The installer creates a timestamped backup before changing files.


From backend:

```powershell
pip install PyJWT cryptography Werkzeug
```

## Backend files

Copy:
- services/auth_service.py
- security/auth.py
- routes/auth.py
- services/incident_store.py
- routes/incidents.py

Apply app_security_patch.txt to the existing app.py.

## Frontend files

Copy:
- components/AuthScreen.jsx
- auth.css
- services/api.js
- App.js

## Environment

Create backend/.env with:

```env
SECRET_KEY=replace-with-a-long-random-secret
JWT_SECRET=replace-with-a-different-long-random-secret
AIOS_DATA_KEY=
AIOS_SSL_CERT=
AIOS_SSL_KEY=
```

If AIOS_DATA_KEY is empty, the app creates backend/data/.aios_data.key and keeps it for application-level encryption at rest.

## First account

The first registered user becomes `admin`. Later accounts default to `analyst`.

Users can choose any valid name, email and password (minimum 6 characters).

## Security model

- Global JWT authentication
- Password hashing with Werkzeug PBKDF2
- Application-level encryption for stored user profiles
- CSRF header protection on mutating APIs
- Role-based authorization
- API rate limiting should be added at deployment edge / reverse proxy for production
- Protected map-risk endpoint
- Persistent SQLite incident store
- Audit/governance remains part of AIOS workflow

## Important

SQLite here uses application-level encryption for sensitive profile payloads. Full database-file encryption requires SQLCipher or an encrypted database service.

Gemini quota cannot be removed in code. The AIOS fallback path should remain enabled so the application continues operating when the external model quota is exhausted.
