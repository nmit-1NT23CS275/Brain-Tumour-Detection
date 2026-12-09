# Deployment Guide

## Local deployment

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Community Cloud

1. Push the project to a Git repository.
2. Ensure `requirements.txt` is committed.
3. Ensure `runtime.txt` contains the supported Python major/minor version (`3.11`).
4. Set the entrypoint to `app.py`.
5. Add application secrets in the app's Community Cloud settings, not in Git. For
   production, keep `DEMO_MODE` set to `false`, set `APP_ENV` to `production`,
   and provide a unique `AUTH_SESSION_SECRET`. Configure an OTP delivery provider
   (`OTP_PROVIDER=email` with SMTP settings, or a separately installed/configured
   SMS provider) if users need account verification or password recovery. Twilio
   is optional and is not included in the current `requirements.txt`.
6. Confirm the bundled model artifact described below is present before enabling MRI predictions.

The provided MobileNetV2 checkpoint is installed at
`models/exports/best_model.keras`, with metadata selecting MobileNetV2 image
preprocessing. The archive did not include validation metrics or
`model_metadata.json`; the metadata records only the model name, source checkpoint
date, and path. Verify the model on an appropriate held-out dataset before relying
on its predictions. If the artifact is missing, MRI scan controls are disabled.
The source checkpoint was saved on Windows, so its HDF5 weight-group paths were
normalized for Linux before bundling. Keep this portable export; replacing it
with the original checkpoint bytes will reintroduce a model-loading error.

The app reads configuration from environment variables. Streamlit Community Cloud
root-level secrets are also exposed as environment variables, so values such as
`AUTH_SESSION_SECRET`, `APP_BASE_URL`, and SMTP credentials can be entered in its
Secrets settings. Set `APP_BASE_URL` to the deployed app URL when using invitation
links. Optional online AI reports and web search require their respective LLM and
Tavily credentials. Never commit `.streamlit/secrets.toml` or real credentials.

The application stores accounts, scans, and related records in a local SQLite file.
Community Cloud's local filesystem is not durable storage; data can be lost when an
app restarts or is redeployed. Do not use real patient records on this public demo.
Use a persistent external database and an appropriate privacy/security review before
handling sensitive information.

The classifier loader specifically expects
`models/exports/best_model.keras`; this deployment uses the supplied
`MobileNetV2.keras` checkpoint under that path. It is a complete serialized
MobileNetV2 model with the expected input shape and four output classes, but it
was not verified as the training pipeline's highest-scoring model across all
backbones. Do not present its predictions as clinically validated. If a
subsequently verified model is larger than GitHub's 100 MB per-file limit, store
it using an approved model-hosting approach rather than forcing it into ordinary
Git.

The `runtime.txt` pin is required because the application uses TensorFlow 2.15.0,
which does not provide a Python 3.14 wheel. `setuptools<81` is retained as a
compatibility guard for build environments that still import `pkg_resources`;
PyArrow 15.0.2 is installed from its Python 3.11 wheel rather than built from
source.

## Vercel compatibility

This repository is a Streamlit application, not a Flask application. The top-level
`app.py` intentionally defines Streamlit pages and `main()`; it does not define a
Flask WSGI object named `app`, `application`, or `handler`. Therefore Vercel's
Flask/Python entrypoint detection error cannot be fixed by adding an alias without
replacing the existing application architecture and UI.

Vercel is not a supported deployment target for the current application because:

- Streamlit requires a long-lived application server and WebSocket session model.
- The project pins TensorFlow 2.15, while current Vercel Python runtimes target newer
  Python versions and serverless function bundle limits apply.
- No trained `models/exports/best_model.keras` artifact is tracked in this repository.
  The application cannot provide production inference until that artifact is supplied
  through a suitable deployment volume or inference service.

Deploy this project with Streamlit Community Cloud or a persistent Python host. A
Vercel deployment requires a separate Flask/API migration and a separately hosted
inference service; that migration must not be presented as a configuration-only fix.

## Server deployment

Use a Windows or Linux host with:

- Python `3.10` or `3.11`
- TensorFlow `2.15.x`
- Enough RAM for transfer-learning inference and training

Run with:

```powershell
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

## Production notes

- Replace the simulated demo OTP flow in authentication/auth.py with an integration to a real SMS gateway provider (e.g. Twilio, MSG91, AWS SNS) before production deployment.
- `brain_tumour.db` is a local development database and is ignored by Git; do not
  rely on it for durable Community Cloud storage.
- Keep trained model files under `models/exports/`.
- Store sensitive configuration in Community Cloud Secrets or environment variables,
  never in committed files.
