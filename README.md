# dz-support-bot 🇩🇿

A lightweight customer-support bot for Algerian shops. The first version uses FAQ matching and is designed to understand Arabic, French, and common Algerian Darija written in Arabic or Latin characters (Arabizi).

## Features

- FAQ answers loaded from `data/faq.json`
- Basic normalization for Arabic, French, and Darija/Arabizi (e.g. `ch7al`, `wach`, `win`)
- Simple sentiment detection for frustrated customers
- Human handoff when confidence is low or the customer appears upset
- FastAPI endpoint and optional Telegram polling integration
- SQLite conversation log

## Quick start

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and set your Telegram token if you want Telegram.

3. Start the API:

   ```bash
   uvicorn app.main:app --reload
   ```

4. Open http://127.0.0.1:8000/docs and test `POST /chat`.

## API example

Request:

```json
{"message":"ch7al livraison l Barika ?","customer_id":"demo-1"}
```

Response (example):

```json
{
  "reply": "سعر التوصيل يختلف حسب الولاية. أخبرنا بولايتك لنؤكد لك السعر.",
  "handed_off": false,
  "reason": null,
  "matched_faq": "delivery"
}
```

## Telegram

Set `TELEGRAM_BOT_TOKEN` in `.env`, then run:

```bash
python -m app.telegram_bot
```

The Telegram bot uses long polling for easy local testing. Keep the token private.

## Android app

The native Android client is in `app/src/main`. It sends chat messages to `POST /chat`.

For a local emulator, the default API address is `http://10.0.2.2:8000`, which maps the emulator to the server on the host machine.

1. Start the FastAPI server:

   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```

2. Open this repository in Android Studio and run the `app` module on an emulator or device.

For a physical phone, change `API_BASE_URL` in `app/build.gradle` to the host computer's LAN IP, for example:

```gradle
buildConfigField "String", "API_BASE_URL", "\"http://192.168.1.20:8000\""
```

For production, use HTTPS and replace the development cleartext network configuration.

## Customize the shop

Edit `data/faq.json`. Each FAQ has an ID, keywords, and a response. Replace the sample shop details with real prices, delivery rules, and opening hours.

## Notes

- This MVP uses transparent keyword matching, not a generative AI model.
- Sentiment detection is a small rule-based baseline; it will need evaluation on real Algerian Darija examples before production use.
- Human handoff is recorded in SQLite and returned in the API response. A production deployment should connect this event to a staffed dashboard or notification channel.
