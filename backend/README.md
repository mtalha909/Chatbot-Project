# Inkling backend (FastAPI)

The API that sits between the React app and an LLM. No database yet —
conversations still live in the browser's memory on the frontend. This
just replaces the old client-side mock with a real network round trip
and a real (or mock) model behind it.

## Run it

**Windows (PowerShell) — easiest path:**
```powershell
cd backend
.\setup.ps1      # one-time: creates .venv, installs deps, copies .env.example -> .env
.\run.ps1        # every time: activates .venv and starts the server
```
If PowerShell refuses to run either script ("running scripts is disabled"),
run this once, then try again:
```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

**macOS/Linux, or doing it by hand:**
```bash
python -m venv .venv
source .venv/bin/activate        # Windows equivalent: .venv\Scripts\Activate.ps1

pip install -r requirements.txt
cp .env.example .env

uvicorn app.main:app --reload --port 8000
```

Whichever way you start it, **the terminal prompt should show `(.venv)`
before you run uvicorn.** If it doesn't, packages you `pip install` land
in the wrong place and you'll get `ModuleNotFoundError` even though the
install "succeeded."

Check it's alive: open `http://localhost:8000/api/health` — you should
see `{"status":"ok","llm_provider":"mock","auth_required":false}`.

With `LLM_PROVIDER=mock` (the default), no API key is needed. Every
reply is one of a few canned sentences streamed back word-by-word — but
it's genuinely coming from this server now, not simulated in the
browser like before.

## Switching to a real model

Pick one in `.env`:

**OpenAI**
```bash
pip install openai
```
```
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
```

**Gemini**
```bash
pip install google-genai
```
```
LLM_PROVIDER=gemini
GEMINI_API_KEY=...
GEMINI_MODEL=gemini-2.5-flash
```

Nothing else changes — the router and the frontend don't know which
provider is behind `/api/chat/stream`.

## Connecting the frontend

In the React project's `.env`:
```
VITE_API_BASE_URL=http://localhost:8000
```
Run the backend and the frontend (`npm run dev`) side by side. The
`useConversations` hook now calls this API and streams the reply into
the same message bubble it always did — the UI itself didn't need to
change, only where the text comes from.

## Endpoints

| Method | Path | What it does |
|---|---|---|
| GET | `/api/health` | Server status, active LLM provider, live MongoDB ping |
| POST | `/api/chat/stream` | Send `{ conversation_id, messages: [{role, content}, ...] }`, get the reply streamed back as plain text. Saved to MongoDB automatically if the request is from a signed-in user. |
| GET | `/api/conversations` | Signed-in user's saved conversations, most recent first. Empty list for guests. |
| DELETE | `/api/conversations/{id}` | Deletes one of the signed-in user's conversations. |
| POST | `/api/voice/transcribe` | Send an audio file (multipart, field name `audio`), get back `{ "text": "..." }` |

`messages` should be the **full conversation so far**, oldest first —
that's what gives the model multi-turn memory. The frontend already
does this.

## Auth (optional, off by default)

`REQUIRE_AUTH=false` in `.env` means the endpoint is open — good for
getting the plumbing working first. When you're ready to require a
signed-in user:

1. Clerk Dashboard → your app → find the JWKS URL (under API keys / Show JWKS URL)
2. Set `CLERK_JWKS_URL` and `CLERK_ISSUER` in `.env`
3. Set `REQUIRE_AUTH=true`

The frontend already sends the Clerk session token on every request
(via `useAuth().getToken()`), so no frontend changes are needed when
you flip this on — it just starts being checked.

## Persistence (MongoDB)

Conversations are now saved for signed-in users. Uses PyMongo's native
async client (not Motor — MongoDB is phasing that out).

**Local setup (what you already have with Compass):**

1. Make sure MongoDB Community Server is actually running, not just
   Compass — Compass is a GUI, it needs a real `mongod` process to
   connect to. If you installed the Community Server alongside Compass,
   it usually runs as a Windows service automatically. Check with
   Compass by connecting to `mongodb://localhost:27017` — if that
   connects, you're set.
2. In `backend/.env`, leave `MONGODB_URI=mongodb://localhost:27017` as-is.
3. That's it — the backend creates the `inkling` database and a
   `conversations` collection automatically the first time it saves
   anything. Refresh Compass after your first signed-in message to see
   the collection appear.

**One extra requirement beyond MongoDB itself:** saving a conversation
means knowing *which* signed-in user it belongs to, which means the
backend needs to verify your Clerk session token — even though
`REQUIRE_AUTH` can stay `false`. Set these two in `.env` (Clerk
Dashboard → your app → API keys → "Show JWKS URL"):
```
CLERK_JWKS_URL=https://<your-domain>.clerk.accounts.dev/.well-known/jwks.json
CLERK_ISSUER=https://<your-domain>.clerk.accounts.dev
```
Without these, chatting still works for everyone, but nothing gets
saved — `/api/conversations` will just return an empty list.

Check `GET /api/health` any time — it now pings MongoDB directly and
reports `"mongodb_connected": true/false`.

## Voice input & output

**Input (speech-to-text)** is real now — click the mic, speak, click it
again (or it can be extended to auto-stop on silence later). The
browser records audio with `MediaRecorder`, sends it to
`POST /api/voice/transcribe`, and the transcript gets dropped into the
message box. Uses Gemini by default (`TRANSCRIPTION_PROVIDER=gemini`),
reusing your existing `GEMINI_API_KEY` — no second key needed. Switch
to OpenAI's transcription model by setting `TRANSCRIPTION_PROVIDER=openai`
and `OPENAI_API_KEY`.

**Output (text-to-speech)** uses the browser's built-in
`speechSynthesis` API instead of a backend call — click the speaker
icon under any assistant reply. This was a deliberate choice over
Gemini's TTS: Gemini's TTS models are still in preview, return raw PCM
audio that needs manual WAV-header conversion to play in a browser, and
add a network round-trip for something the browser already does
instantly and for free. If you want higher-quality or multilingual
voices later, Gemini TTS (`gemini-*-tts` models, `response_modalities:
["AUDIO"]`) or OpenAI's TTS API are the natural upgrades — just know
you're trading simplicity for audio quality.

## What's still missing (on purpose)

- **WebSockets / RSC** — this uses plain HTTP streaming, which is
  simpler and works fine for one reply at a time. WebSockets become
  worth it if you add things like typing-presence between multiple
  users or server-pushed events unrelated to a request.
- **Renaming/pinning conversations, pagination** — `list_conversations`
  currently caps at 200 and always returns everything; fine for a demo,
  worth revisiting if this becomes a real multi-user app.
- **Higher-quality TTS** — see the Voice section above for the
  Gemini/OpenAI TTS upgrade path if the browser's built-in voices
  aren't good enough for a demo.

## Project structure

```
app/
  main.py                     FastAPI app, CORS, lifespan
  config.py                   settings from .env
  schemas.py                  request/response models
  auth.py                     Clerk JWT verification (optional-enforce + best-effort)
  db.py                       MongoDB connection (PyMongo async), lifespan-managed
  routers/
    health.py                 GET /api/health (+ live Mongo ping)
    chat.py                   POST /api/chat/stream (streams + persists)
    conversations.py          GET/DELETE /api/conversations
    voice.py                  POST /api/voice/transcribe
  repositories/
    conversations.py          all MongoDB queries live here
  services/
    llm.py                    picks a chat provider based on LLM_PROVIDER
    transcription.py          picks a transcriber based on TRANSCRIPTION_PROVIDER
    providers/
      base.py                 interface every chat provider implements
      mock_provider.py        canned replies, no key needed (default)
      openai_provider.py
      gemini_provider.py
      transcription_base.py   interface every transcriber implements
      gemini_transcriber.py
      openai_transcriber.py
```
