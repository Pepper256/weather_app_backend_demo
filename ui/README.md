# Backend API Tester UI

A minimal browser-based tester for the FastAPI backend. It sends real HTTP
requests and displays the status code, headers, and response body.

This is a testing tool only; it is not intended to be a production frontend.

## Run the backend

From the project root:

```powershell
uvicorn app.main:app --reload --port 8000
```

## Run this tester

Serve the `ui/` directory with any static file server. For example, from the
project root:

```powershell
python -m http.server 5500 --directory ui
```

Then open:

```text
http://127.0.0.1:5500
```

Do not open `index.html` through `file://` unless necessary; serving it over HTTP
keeps browser request behavior consistent.

## How to use it

1. Check the **Base URL**. The default is `http://127.0.0.1:8000`.
2. Choose a preset under **Quick tests**, or enter a method and path manually.
3. Add query parameters and, for `POST` / `PATCH`, a JSON body.
4. Click **Send request** or press `Ctrl+Enter`.
5. Inspect the response status, headers, and body.

## Included presets

- Health check
- YouTube search
- List locations
- List daily weather
- Current weather
- Export daily weather as JSON
- Create a weather query

The YouTube preset sends:

```text
GET /api/v1/youtube/videos?query=weather&location=Toronto&max_videos=3
```

## Notes

- The backend must allow the browser origin. The current backend CORS settings
  allow all origins, so the default setup works.
- A network error means the backend is not running, the Base URL is wrong, or
  the request was blocked before a response was received.
- Binary responses such as PDF exports are not rendered as text; the tester
  shows a download link instead.
- The Base URL is saved in `localStorage` after it is changed.
