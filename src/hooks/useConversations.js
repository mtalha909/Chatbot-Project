import { useCallback, useEffect, useRef, useState } from "react";
import { useAuth } from "@clerk/react";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const EMPTY_NEW_CHAT = () => ({
  id: `c-${Date.now()}`,
  title: "New conversation",
  group: "Today",
  messages: [],
});

const fmtTime = (date) =>
  date.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" });

/**
 * Owns all conversation state and talks to the real FastAPI backend.
 *
 * - Signed OUT: starts with an empty conversation; nothing is saved.
 * - Signed IN: loads real history from GET /api/conversations on mount,
 *   and every exchange sent from here on is persisted server-side
 *   (the backend does the actual saving, keyed by your Clerk user id —
 *   see backend/app/routers/chat.py). Refreshing the page re-fetches
 *   the same history instead of losing it.
 *
 * `messages` is sent in full on every request so the backend/model has
 * real multi-turn context, not just the latest message.
 */
export function useConversations() {
  const { getToken, isLoaded, isSignedIn } = useAuth();
  const initialConversation = useRef(EMPTY_NEW_CHAT()).current;

  const [conversations, setConversations] = useState([initialConversation]);
  const [activeId, setActiveId] = useState(initialConversation.id);
  const [isTyping, setIsTyping] = useState(false);
  const [isStreaming, setIsStreaming] = useState(false);
  const [isLoadingHistory, setIsLoadingHistory] = useState(false);
  const [error, setError] = useState(null);

  const abortRef = useRef(null);

  const active = conversations.find((c) => c.id === activeId) || null;

  // Load (or clear) history whenever sign-in state changes.
  useEffect(() => {
    if (!isLoaded) return;

    if (!isSignedIn) {
      const fresh = EMPTY_NEW_CHAT();
      setConversations([fresh]);
      setActiveId(fresh.id);
      return;
    }

    let cancelled = false;

    (async () => {
      setIsLoadingHistory(true);
      try {
        const token = await getToken();
        const res = await fetch(`${API_BASE_URL}/api/conversations`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (!res.ok) throw new Error(`Backend responded with ${res.status}`);
        const data = await res.json();
        if (cancelled) return;

        if (data.length > 0) {
          setConversations(data);
          setActiveId(data[0].id);
        } else {
          const fresh = EMPTY_NEW_CHAT();
          setConversations([fresh]);
          setActiveId(fresh.id);
        }
      } catch {
        if (!cancelled) {
          setError("Couldn't load your saved conversations. Is the backend running?");
        }
      } finally {
        if (!cancelled) setIsLoadingHistory(false);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [isLoaded, isSignedIn, getToken]);

  const updateActiveMessages = useCallback(
    (updater) => {
      setConversations((prev) =>
        prev.map((c) => (c.id === activeId ? { ...c, messages: updater(c.messages) } : c))
      );
    },
    [activeId]
  );

  const stopStreaming = useCallback(() => {
    abortRef.current?.abort();
    setIsStreaming(false);
    setIsTyping(false);
    updateActiveMessages((msgs) => msgs.map((m) => (m.streaming ? { ...m, streaming: false } : m)));
  }, [updateActiveMessages]);

  const sendMessage = useCallback(
    async (text) => {
      const trimmed = text.trim();
      if (!trimmed || isStreaming) return;

      setError(null);
      const userMsg = { id: `u-${Date.now()}`, role: "user", content: trimmed, time: fmtTime(new Date()) };

      const wasEmpty = (active?.messages || []).length === 0;

      // Build the full history (including the message we're about to send)
      // so the backend gets real multi-turn context.
      const history = [...(active?.messages || []), userMsg]
        .filter((m) => !m.streaming || m.content)
        .map((m) => ({ role: m.role, content: m.content }));

      updateActiveMessages((msgs) => [...msgs, userMsg]);

      // Mirror the backend's title-from-first-message logic locally so the
      // sidebar updates instantly instead of waiting for a re-fetch.
      if (wasEmpty) {
        const shortTitle = trimmed.length > 48 ? trimmed.slice(0, 48).trimEnd() + "…" : trimmed;
        setConversations((prev) =>
          prev.map((c) => (c.id === activeId ? { ...c, title: shortTitle } : c))
        );
      }

      setIsTyping(true);
      setIsStreaming(true);

      const assistantId = `a-${Date.now()}`;
      const controller = new AbortController();
      abortRef.current = controller;

      try {
        const token = isSignedIn ? await getToken() : null;

        const res = await fetch(`${API_BASE_URL}/api/chat/stream`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            ...(token ? { Authorization: `Bearer ${token}` } : {}),
          },
          body: JSON.stringify({ conversation_id: activeId, messages: history }),
          signal: controller.signal,
        });

        if (!res.ok || !res.body) {
          throw new Error(`Backend responded with ${res.status}`);
        }

        setIsTyping(false);
        updateActiveMessages((msgs) => [
          ...msgs,
          { id: assistantId, role: "assistant", content: "", time: fmtTime(new Date()), streaming: true },
        ]);

        const reader = res.body.getReader();
        const decoder = new TextDecoder();

        // eslint-disable-next-line no-constant-condition
        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          const chunk = decoder.decode(value, { stream: true });
          updateActiveMessages((msgs) =>
            msgs.map((m) => (m.id === assistantId ? { ...m, content: m.content + chunk } : m))
          );
        }

        updateActiveMessages((msgs) =>
          msgs.map((m) => (m.id === assistantId ? { ...m, streaming: false } : m))
        );
      } catch (err) {
        if (err.name !== "AbortError") {
          setError("Couldn't reach the backend. Is it running on " + API_BASE_URL + "?");
          updateActiveMessages((msgs) => msgs.filter((m) => m.id !== assistantId));
        }
      } finally {
        setIsTyping(false);
        setIsStreaming(false);
      }
    },
    [activeId, active, isStreaming, isSignedIn, updateActiveMessages, getToken]
  );

  const newChat = useCallback(() => {
    const fresh = EMPTY_NEW_CHAT();
    setConversations((prev) => [fresh, ...prev]);
    setActiveId(fresh.id);
  }, []);

  return {
    conversations,
    active,
    activeId,
    setActiveId,
    isTyping,
    isStreaming,
    isLoadingHistory,
    error,
    sendMessage,
    stopStreaming,
    newChat,
  };
}
