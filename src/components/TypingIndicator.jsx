import Logo from "./Logo.jsx";

export default function TypingIndicator() {
  return (
    <div className="msg-row assistant">
      <div className="avatar" aria-hidden="true">
        <Logo size={18} />
      </div>
      <div className="msg-body">
        <div className="typing" aria-label="Assistant is typing">
          <span className="dot" />
          <span className="dot" />
          <span className="dot" />
        </div>
      </div>
    </div>
  );
}
