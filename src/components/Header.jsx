import { Menu, X, Sun, Moon } from "lucide-react";
import "./Header.css";

export default function Header({ title, theme, onToggleTheme, sidebarOpen, onToggleSidebar, authControls }) {
  return (
    <header className="header">
      <div className="header-left">
        <button className="menu-btn" onClick={onToggleSidebar} aria-label="Toggle sidebar">
          {sidebarOpen ? <X size={18} /> : <Menu size={18} />}
        </button>
        <span className="header-title">{title || "Nexus"}</span>
      </div>

      <div className="header-actions">
        {authControls}
        <button className="icon-btn" onClick={onToggleTheme} aria-label="Toggle theme">
          {theme === "light" ? <Moon size={15} /> : <Sun size={15} />}
        </button>
      </div>
    </header>
  );
}
