import requests
from django.conf import settings
from datetime import datetime
from base64 import b64encode


# -----------------------------
# Get Daraja Access Token
# -----------------------------
def get_access_token():
    """
    Generate an access token from Safaricom Daraja API
    """
    url = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"
    response = requests.get(url, auth=(settings.MPESA_CONSUMER_KEY, settings.MPESA_CONSUMER_SECRET))

    if response.status_code != 200:
        raise Exception("Failed to get access token from Daraja")

    return response.json().get("access_token")


# -----------------------------
# Initiate STK Push
# -----------------------------
def stk_push(phone_number, amount):
    """
    Trigger an M-Pesa STK Push payment
    :param phone_number: str (format: 2547XXXXXXXX)
    :param amount: int or str (amount in KES)
    :return: dict (Daraja API response)
    """
    access_token = get_access_token()

    # Ensure amount is an integer
    amount = int(amount)

    # Generate timestamp and password
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    password_str = settings.MPESA_SHORTCODE + settings.MPESA_PASSKEY + timestamp
    password = b64encode(password_str.encode()).decode()

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }

    payload = {
        "BusinessShortCode": settings.MPESA_SHORTCODE,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": amount,
        "PartyA": phone_number,
        "PartyB": settings.MPESA_SHORTCODE,
        "PhoneNumber": phone_number,
        "CallBackURL": settings.MPESA_CALLBACK_URL,
        "AccountReference": "CourseRec Payment",
        "TransactionDesc": "Payment for course recommendation services",
    }

    url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"

    response = requests.post(url, json=payload, headers=headers)

    if response.status_code != 200:
        raise Exception(f"Daraja API error: {response.text}")

    return response.json()
