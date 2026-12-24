"""Minimal Gemini API client (standard library only)."""
import json
import urllib.error
import urllib.request

DEFAULT_MODEL = "gemini-3.8-flash"
URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"
ERRORS = {400: "Request rejected. Check your API key.", 403: "This API key is not allowed.",
          404: "Model not found. Change the model name in the chat window.",
          429: "Free limit reached. Try again later.", 503: "The AI service is busy. Try again."}


def ask(key, history, model=DEFAULT_MODEL, opener=urllib.request.urlopen, audio=None):
    """history is a list of (role, text), where role is 'user' or 'model'."""
    body = {"contents": [{"role": r, "parts": [{"text": t}]} for r, t in history]}
    if audio:
        body["contents"][-1]["parts"].append({"inline_data": {"mime_type": "audio/wav", "data": audio}})
    request = urllib.request.Request(
        URL.format(model), data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with opener(request, timeout=60) as response:
            data = json.load(response)
        parts = data["candidates"][0]["content"]["parts"]
        text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    except urllib.error.HTTPError as err:
        raise RuntimeError(ERRORS.get(err.code, f"AI error {err.code}.")) from None
    except OSError:
        raise RuntimeError("Could not connect. Check your internet.") from None
    except (KeyError, IndexError, ValueError):
        raise RuntimeError("The AI sent no readable answer.") from None
    if not text:
        raise RuntimeError("The AI sent an empty answer.")
    return text
