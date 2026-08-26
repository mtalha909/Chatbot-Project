import { Plus } from "lucide-react";
import Logo from "./Logo.jsx";
import "./Sidebar.css";

export default function Sidebar({ conversations, activeId, onSelect, onNewChat, open, isLoading }) {
  const grouped = conversations.reduce((acc, c) => {
    (acc[c.group] = acc[c.group] || []).push(c);
    return acc;
  }, {});

  return (
    <aside className={`sidebar ${open ? "open" : ""}`}>
      <div className="brand">
        <Logo size={20} />
        <span className="brand-word">Nexus</span>
      </div>

      <button className="new-chat" onClick={onNewChat}>
        <Plus size={16} /> New chat
      </button>

      <div className="conv-scroll">
        {isLoading && <div className="conv-loading">Loading your conversations…</div>}
        {Object.entries(grouped).map(([group, items]) => (
          <div key={group}>
            <div className="date-divider">
              <span>{group}</span>
            </div>
            {items.map((c) => (
              <button
                key={c.id}
                className={`conv-item ${c.id === activeId ? "active" : ""}`}
                onClick={() => onSelect(c.id)}
              >
                <div className="conv-title">{c.title}</div>
              </button>
            ))}
          </div>
        ))}
      </div>
    </aside>
  );
}
