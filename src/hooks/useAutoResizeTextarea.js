import { useEffect } from "react";

// Grows a textarea with its content up to maxHeight, then scrolls.
export function useAutoResizeTextarea(ref, value, maxHeight = 140) {
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    el.style.height = "auto";
    el.style.height = Math.min(el.scrollHeight, maxHeight) + "px";
  }, [ref, value, maxHeight]);
}
