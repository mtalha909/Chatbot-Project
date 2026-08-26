import { Volume2, VolumeX } from "lucide-react";
import Logo from "./Logo.jsx";

export default function MessageBubble({ msg, isSpeaking, onToggleSpeak }) {
  const isUser = msg.role === "user";
  const canSpeak = !isUser && !msg.streaming && msg.content && onToggleSpeak;

  return (
    <div className={`msg-row ${isUser ? "user" : "assistant"}`}>
      {!isUser && (
        <div className="avatar" aria-hidden="true">
          <Logo size={18} />
        </div>
      )}
      <div className="msg-body">
        <div className={`bubble ${isUser ? "user" : "assistant"}`}>
          {msg.content}
          {msg.streaming && <span className="cursor">▍</span>}
        </div>
        {canSpeak && (
          <div className="msg-actions">
            <button
              className={`action-btn ${isSpeaking ? "on" : ""}`}
              onClick={onToggleSpeak}
              aria-label={isSpeaking ? "Stop reading aloud" : "Read aloud"}
              title={isSpeaking ? "Stop reading aloud" : "Read aloud"}
            >
              {isSpeaking ? <VolumeX size={16} /> : <Volume2 size={16} />}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
