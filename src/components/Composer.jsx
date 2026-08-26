import { useRef, useState } from "react";
import { Loader2, Mic, Send, Square } from "lucide-react";
import { useAutoResizeTextarea } from "../hooks/useAutoResizeTextarea.js";
import "./Composer.css";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

// MediaRecorder's supported mime types vary by browser — pick the best
// one available rather than hardcoding, so this doesn't silently break
// on Safari/Firefox.
function pickMimeType() {
  const candidates = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4"];
  for (const type of candidates) {
    if (window.MediaRecorder?.isTypeSupported?.(type)) return type;
  }
  return ""; // let the browser choose its own default
}

export default function Composer({ onSend, isStreaming, onStop }) {
  const [input, setInput] = useState("");
  const [isRecording, setIsRecording] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [voiceError, setVoiceError] = useState(null);

  const textareaRef = useRef(null);
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);

  useAutoResizeTextarea(textareaRef, input);

  const handleSend = () => {
    if (!input.trim() || isStreaming) return;
    onSend(input);
    setInput("");
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const transcribe = async (blob) => {
    setIsTranscribing(true);
    try {
      const formData = new FormData();
      formData.append("audio", blob, "recording.webm");

      const res = await fetch(`${API_BASE_URL}/api/voice/transcribe`, {
        method: "POST",
        body: formData,
      });

      if (!res.ok) throw new Error(`Transcription failed (${res.status})`);
      const data = await res.json();

      if (data.text) {
        setInput((prev) => (prev ? prev + " " : "") + data.text);
      }
      textareaRef.current?.focus();
    } catch {
      setVoiceError("Couldn't transcribe that — try again, or check the backend is running.");
    } finally {
      setIsTranscribing(false);
    }
  };

  const stopRecording = () => {
    mediaRecorderRef.current?.stop(); // onstop handles the rest
  };

  const startRecording = async () => {
    setVoiceError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const mimeType = pickMimeType();
      const recorder = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);
      chunksRef.current = [];

      recorder.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };

      recorder.onstop = () => {
        stream.getTracks().forEach((track) => track.stop());
        setIsRecording(false);

        const blob = new Blob(chunksRef.current, { type: mimeType || "audio/webm" });
        if (blob.size > 0) transcribe(blob);
      };

      recorder.start();
      mediaRecorderRef.current = recorder;
      setIsRecording(true);
    } catch {
      setVoiceError("Microphone access was blocked or isn't available in this browser.");
    }
  };

  const toggleMic = () => {
    if (isRecording) {
      stopRecording();
    } else if (!isTranscribing) {
      startRecording();
    }
  };

  const placeholder = isRecording ? "Listening…" : isTranscribing ? "Transcribing…" : "Message Nexus...";

  return (
    <div className="composer-wrap">
      <div className="composer">
        <button
          className={`mic-btn ${isRecording ? "on" : ""}`}
          onClick={toggleMic}
          disabled={isTranscribing}
          aria-label={isRecording ? "Stop recording" : "Voice input"}
        >
          <span className="mic-ring" />
          {isTranscribing ? <Loader2 size={16} className="spin" /> : <Mic size={16} />}
        </button>

        <textarea
          ref={textareaRef}
          rows={1}
          placeholder={placeholder}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={isTranscribing}
        />

        {isStreaming ? (
          <button className="send-btn" onClick={onStop} aria-label="Stop generating">
            <Square size={14} fill="currentColor" />
          </button>
        ) : (
          <button className="send-btn" disabled={!input.trim()} onClick={handleSend} aria-label="Send">
            <Send size={15} />
          </button>
        )}
      </div>
      {voiceError ? (
        <div className="voice-error">{voiceError}</div>
      ) : (
        <div className="hint">Chatbot can make mistakes. Verify the info properly.</div>
      )}
    </div>
  );
}
