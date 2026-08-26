import { useEffect, useRef, useState } from "react";
import MessageBubble from "./MessageBubble.jsx";
import TypingIndicator from "./TypingIndicator.jsx";
import EmptyState from "./EmptyState.jsx";
import "./ChatWindow.css";

export default function ChatWindow({ messages, isTyping, onPickSuggestion, conversationId }) {
  const scrollRef = useRef(null);
  const [speakingId, setSpeakingId] = useState(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isTyping]);

  // Stop any reading in progress when switching conversations, and on
  // unmount — otherwise voice output would keep playing over a chat
  // you've already navigated away from.
  useEffect(() => {
    window.speechSynthesis?.cancel();
    setSpeakingId(null);
    return () => window.speechSynthesis?.cancel();
  }, [conversationId]);

  const toggleSpeak = (msg) => {
    const synth = window.speechSynthesis;
    if (!synth) return;

    if (speakingId === msg.id) {
      synth.cancel();
      setSpeakingId(null);
      return;
    }

    synth.cancel(); // only one message speaks at a time
    const utterance = new SpeechSynthesisUtterance(msg.content);
    utterance.onend = () => setSpeakingId(null);
    utterance.onerror = () => setSpeakingId(null);
    synth.speak(utterance);
    setSpeakingId(msg.id);
  };

  if (messages.length === 0 && !isTyping) {
    return <EmptyState onPick={onPickSuggestion} />;
  }

  return (
    <div className="messages" ref={scrollRef}>
      {messages.map((m) => (
        <MessageBubble
          key={m.id}
          msg={m}
          isSpeaking={speakingId === m.id}
          onToggleSpeak={m.role === "assistant" ? () => toggleSpeak(m) : null}
        />
      ))}
      {isTyping && <TypingIndicator />}
    </div>
  );
}
