import { Bot } from "lucide-react";

// App brand mark — a robot icon from lucide-react (matches the app's other
// icons). This one component is reused everywhere: the sidebar brand, the
// assistant avatar, the typing indicator, and the empty-state icon — so
// swapping the icon here changes it across the whole app.
export default function Logo({ size = 20 }) {
  return <Bot size={size} strokeWidth={2} aria-hidden="true" />;
}
