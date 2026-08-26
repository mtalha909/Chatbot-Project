import Logo from "./Logo.jsx";

const SUGGESTIONS = [
  "Explain a concept in simple terms",
  "Help me draft a professional email",
  "Brainstorm ideas for a weekend project",
  "Review and debug my code",
];

export default function EmptyState({ onPick }) {
  return (
    <div className="empty">
      <div className="empty-inner">
        <div className="empty-logo">
          <Logo size={26} />
        </div>
        <h1>What can I help with?</h1>
        <div className="chips">
          {SUGGESTIONS.map((s) => (
            <button key={s} className="chip" onClick={() => onPick?.(s)}>
              {s}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
