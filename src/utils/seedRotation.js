// Gives each message a small, stable rotation (-3deg to 3deg) for the
// "stamped timestamp" look — stable across re-renders since it's derived
// from the message id rather than Math.random().
export function seedRotation(id) {
  let h = 0;
  for (let i = 0; i < id.length; i++) {
    h = (h * 31 + id.charCodeAt(i)) | 0;
  }
  return (Math.abs(h) % 7) - 3;
}
