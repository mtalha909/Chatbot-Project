import { useState } from "react";
import Sidebar from "./components/Sidebar.jsx";
import Header from "./components/Header.jsx";
import ChatWindow from "./components/ChatWindow.jsx";
import Composer from "./components/Composer.jsx";
import { useConversations } from "./hooks/useConversations.js";
import "./App.css";
import { Show, SignInButton, SignUpButton, UserButton } from "@clerk/react";

export default function App() {
  const [theme, setTheme] = useState("light");
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const {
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
  } = useConversations();

  const handleSelectConversation = (id) => {
    setActiveId(id);
    setSidebarOpen(false);
  };

  const authControls = (
    <div className="auth-controls">
      <Show when="signed-out">
        <SignInButton>
          <button className="auth-button auth-button-secondary">Sign in</button>
        </SignInButton>
        <SignUpButton>
          <button className="auth-button">Sign up</button>
        </SignUpButton>
      </Show>
      <Show when="signed-in">
        <UserButton />
      </Show>
    </div>
  );

  return (
    <div className="app-root" data-theme={theme}>
      <div className="shell">
        <div className={`backdrop ${sidebarOpen ? "open" : ""}`} onClick={() => setSidebarOpen(false)} />

        <Sidebar
          conversations={conversations}
          activeId={activeId}
          onSelect={handleSelectConversation}
          onNewChat={() => {
            newChat();
            setSidebarOpen(false);
          }}
          open={sidebarOpen}
          isLoading={isLoadingHistory}
        />

        <div className="main">
          <Header
            title={active?.title}
            theme={theme}
            onToggleTheme={() => setTheme((t) => (t === "light" ? "dark" : "light"))}
            sidebarOpen={sidebarOpen}
            onToggleSidebar={() => setSidebarOpen((v) => !v)}
            authControls={authControls}
          />

          <ChatWindow
            messages={active?.messages || []}
            isTyping={isTyping}
            onPickSuggestion={sendMessage}
            conversationId={activeId}
          />

          {error && <div className="error-banner">{error}</div>}

          <Composer onSend={sendMessage} isStreaming={isStreaming} onStop={stopStreaming} />
        </div>
      </div>
    </div>
  );
}
