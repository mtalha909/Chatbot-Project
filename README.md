# Inkling — chatbot UI (React frontend)

This is the frontend-only piece of the chatbot project: a full chat interface
with conversation history, streaming replies, a typing indicator, and a
voice-input button. There's no backend yet on purpose — assistant replies
are simulated so you can see and demo the UI before Clerk, a database, or a
real model API are wired in.

## Run it

```bash
npm install
npm run dev
```

Then open the local URL Vite prints (usually `http://localhost:5173`).

## What's actually working right now

- Switching between conversations, grouped by date, with a working "New chat"
- Sending a message, seeing a typing indicator, then a word-by-word streamed reply (simulated, with slightly randomized timing so it doesn't feel robotic)
- Stopping generation mid-stream (the send button turns into a stop button while streaming)
- A voice-input button that "listens" for ~2 seconds and drops a placeholder transcript into the box
- Light/dark theme toggle
- Responsive layout — the sidebar becomes a slide-out drawer under ~760px

## What's intentionally stubbed

Everything that needs a backend is mocked in one place so it's easy to find
and replace:

| Feature | Where it's mocked | What to do next |
|---|---|---|
| Voice input | `src/components/Composer.jsx` → `toggleMic` | Swap the `setTimeout` for a real recording + Whisper (or Gemini) transcription call |
| Auth | not present | Add Clerk/Firebase around the whole app; `activeId`/conversations would then be scoped to the signed-in user |

For multi-turn memory, send the conversation's full message array (or the
last N messages) as context with each request — not just the latest one.

## Project structure

```
src/
  components/
    Sidebar.jsx        conversation list, grouped by date
    Header.jsx          conversation title, theme toggle, mobile menu
    ChatWindow.jsx       message list + auto-scroll + empty state
    MessageBubble.jsx    a single message
    TypingIndicator.jsx  animated "…" bubble
    EmptyState.jsx       shown when a conversation has no messages yet
    Composer.jsx         the input box, mic button, send/stop button
  hooks/
    useConversations.js       conversation state + simulated streaming
    useAutoResizeTextarea.js  grows the input box as you type
  utils/
    seedRotation.js   small helper for the stamped-timestamp look
  App.jsx
  index.css     design tokens (colors, type, spacing) + global styles
```

## Design notes

The visual direction is "paper and ink" rather than a generic AI-chat
template: warm sage background, moss-green and brass accents, no gradients,
asymmetric hand-set message bubbles, and stamp-style rotated timestamps.
Colors and type live as CSS variables at the top of `src/index.css` — change
them there and the whole app follows.
