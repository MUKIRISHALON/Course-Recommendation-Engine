# Course Recommendation Engine

A Django-based Course Recommendation Engine with student and admin dashboards. Includes an M-Pesa (Daraja) STK Push integration for handling payments in the sandbox.

---

## Features
- Student and admin dashboards
- Course/unit recommendations
- Grade management
- User registration and authentication
- M-Pesa STK Push (Daraja) payment integration (sandbox)

---

## Repository layout (important files)
- `manage.py` — Django management entry
- `db.sqlite3` — SQLite database (local)
- `recommender/` — Django app with views, templates, models, and `mpesa.py`
  - `recommender/mpesa.py` — helper functions for Daraja (get access token, `stk_push`)
  - `recommender/views.py` — contains `initiate_payment` and `payment_callback` endpoints
  - `recommender/templates/recommender/payment.html` — payment form
  - `recommender/templates/recommender/student_dashboard.html` — student dashboard (contains payment CTA)
- `courserec/settings.py` — project settings (place MPesa credentials here or in environment variables)

---

## Prerequisites
- Python 3.10+ (project uses Django 6.x)
- A virtual environment (recommended)
- Internet access for Daraja sandbox and CDN assets (Bootstrap)

---

## Setup (Windows / PowerShell)

1. Create and activate a virtual environment (if you don't already have `env/`):

```powershell
python -m venv env
.\env\Scripts\Activate.ps1
```

2. Install dependencies. If you have a `requirements.txt`, run:

```powershell
pip install -r requirements.txt
```

If you don't have `requirements.txt`, install the main packages used:

```powershell
pip install django==6.* requests
```

3. Apply database migrations:

```powershell
python manage.py makemigrations
python manage.py migrate
```

4. (Optional) Create a superuser to access the admin dashboard:

```powershell
python manage.py createsuperuser
```

5. Run the development server:

```powershell
python manage.py runserver
```

Open `http://127.0.0.1:8000/` then log in and go to the Student Dashboard.

---

## M-Pesa (Daraja) STK Push configuration

This project includes a simple Daraja STK Push implementation in `recommender/mpesa.py` and wiring in `recommender/views.py`.

By default some example sandbox keys may already be present in `courserec/settings.py`. For production or for your own sandbox, set the following in your `settings.py` or environment (recommended):

- `MPESA_CONSUMER_KEY` — Daraja consumer key
- `MPESA_CONSUMER_SECRET` — Daraja consumer secret
- `MPESA_SHORTCODE` — Business Shortcode (e.g., sandbox `174379`)
- `MPESA_PASSKEY` — Daraja passkey for the shortcode
- `MPESA_CALLBACK_URL` — Public callback URL that Daraja will post results to (must be reachable from the internet)

Example (already present in `courserec/settings.py` for convenience):

```python
MPESA_CONSUMER_KEY = 'your-key'
MPESA_CONSUMER_SECRET = 'your-secret'
MPESA_SHORTCODE = '174379'
MPESA_PASSKEY = 'your-passkey'
MPESA_CALLBACK_URL = 'https://<your-ngrok-or-host>/recommender/callback/'
```

Important: Daraja sandbox requires a publicly reachable callback URL. You can use `ngrok` to tunnel your localhost. Example:

```powershell
D:\ngrok\ngrok.exe http 8000
```

Then set `MPESA_CALLBACK_URL` to the ngrok URL + the callback path, for example:

```
https://abcd1234.ngrok-free.app/recommender/callback/
```

---

## How to test STK Push (sandbox)

1. Ensure `MPESA_*` settings are configured (see above) and your callback URL is reachable (use `ngrok`).
2. Run the server locally.
3. Log in as a student and go to the Student Dashboard; click **Make a Payment** to open the payment form.
4. Enter a phone number in Daraja sandbox format (e.g., `2547XXXXXXXX`) and an amount (integer KES), then submit.
5. The `initiate_payment` view calls `recommender.mpesa.stk_push` which requests an STK Push from Daraja. The API returns a `CheckoutRequestID` if successful.
6. When the user completes or cancels the payment on their phone, Daraja POSTs the result to `MPESA_CALLBACK_URL`, which is handled by `recommender.views.payment_callback`.

---

## Notes and next steps
- The project currently renders forms with Bootstrap and Tailwind mixed in some places — you may want to standardize on one styling framework.
- Consider persisting payments in a `Payment` model to record receipts, statuses, and relate them to `Student` records.
- For production, never store secret keys in source control. Use environment variables and a secrets manager.

---

## Troubleshooting
- If you get a template error at login or other pages, check the templates under `recommender/templates/recommender/` for syntax errors. I recently fixed a `label_tag(attrs=...)` misuse in the login template.
- If STK Push fails, inspect the server logs for the Daraja response; the `recommender/mpesa.py` functions will raise exceptions on non-200 responses.

---

If you'd like, I can:
- Add a `Payment` model and store callback data to the DB.
- Add an inline payment modal on the Student Dashboard so users can pay without leaving the dashboard.
- Replace the hard-coded `MPESA_*` settings with environment lookups and document how to set them in PowerShell.

Happy to implement any of the next steps — tell me which one you'd like.
