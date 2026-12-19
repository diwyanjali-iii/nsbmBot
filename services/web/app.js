const messagesEl = document.getElementById("messages");
const formEl = document.getElementById("chat-form");
const inputEl = document.getElementById("chat-input");
const voiceBtn = document.getElementById("voice-btn");

let sessionId = null;
let mediaRecorder = null;
let audioChunks = [];

const dockerChat = "/v1/chat"
const dockerVoice = "/v1/voice/query"

const localChat = "http://localhost:8000/v1/chat"
const localVoice = "http://localhost:8000/v1/voice/query"

function appendMessage(role, text, citations = []) {
  const wrap = document.createElement("div");
  wrap.className = `msg ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  wrap.appendChild(bubble);

  if (citations.length > 0) {
    const cites = document.createElement("div");
    cites.className = "citations";
    cites.textContent = "Sources: " + citations.map((c) => c.title || c.doc_id).join(", ");
    wrap.appendChild(cites);
  }

  messagesEl.appendChild(wrap);
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

formEl.addEventListener("submit", async (e) => {
  e.preventDefault();
  const message = inputEl.value.trim();
  if (!message) return;
  inputEl.value = "";
  appendMessage("user", message);

  try {
    const resp = await fetch(dockerChat, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, session_id: sessionId, channel: "web" }),
    });
    const data = await resp.json();
    if (!resp.ok) {
      appendMessage("bot", data?.error?.message || "Something went wrong.");
      return;
    }
    sessionId = data.session_id;
    appendMessage("bot", data.reply, data.citations || []);
  } catch {
    appendMessage("bot", "Unable to reach the assistant API right now.");
  }
});

//   try {
//     const resp = await fetch(localChat, {
//       method: "POST",
//       headers: { "Content-Type": "application/json" },
//       body: JSON.stringify({ message, session_id: sessionId, channel: "web" }),
//     });
//     const data = await resp.json();
//     if (!resp.ok) {
//       appendMessage("bot", data?.error?.message || "Something went wrong.");
//       return;
//     }
//     sessionId = data.session_id;
//     appendMessage("bot", data.reply, data.citations || []);
//   } catch {
//     appendMessage("bot", "Unable to reach the assistant API right now.");
//   }
// });

voiceBtn.addEventListener("click", async () => {
  if (mediaRecorder && mediaRecorder.state === "recording") {
    mediaRecorder.stop();
    voiceBtn.textContent = "Mic";
    return;
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    audioChunks = [];
    mediaRecorder = new MediaRecorder(stream);
    mediaRecorder.ondataavailable = (ev) => audioChunks.push(ev.data);
    mediaRecorder.onstop = async () => {
      const blob = new Blob(audioChunks, { type: "audio/webm" });
      const fd = new FormData();
      fd.append("audio", blob, "query.webm");
      if (sessionId) fd.append("session_id", sessionId);
      fd.append("channel", "web");

      try {
        const resp = await fetch(dockerVoice, { method: "POST", body: fd });
        const data = await resp.json();
        if (!resp.ok) {
          appendMessage("bot", data?.error?.message || "Voice request failed.");
          return;
        }
        sessionId = data.session_id;
        if (data.transcript) appendMessage("user", data.transcript);
        appendMessage("bot", data.reply, data.citations || []);
        if (data.audio_b64) {
          const audio = new Audio(`data:audio/wav;base64,${data.audio_b64}`);
          audio.play().catch(() => {});
        }
      } catch {
        appendMessage("bot", "Voice service unavailable.");
      }
    };
    mediaRecorder.start();
    voiceBtn.textContent = "Stop";
  } catch {
    appendMessage("bot", "Microphone access was denied or is unavailable.");
  }
});

//       try {
//         const resp = await fetch(localVoice, { method: "POST", body: fd });
//         const data = await resp.json();
//         if (!resp.ok) {
//           appendMessage("bot", data?.error?.message || "Voice request failed.");
//           return;
//         }
//         sessionId = data.session_id;
//         if (data.transcript) appendMessage("user", data.transcript);
//         appendMessage("bot", data.reply, data.citations || []);
//         if (data.audio_b64) {
//           const audio = new Audio(`data:audio/wav;base64,${data.audio_b64}`);
//           audio.play().catch(() => {});
//         }
//       } catch {
//         appendMessage("bot", "Voice service unavailable.");
//       }
//     };
//     mediaRecorder.start();
//     voiceBtn.textContent = "Stop";
//   } catch {
//     appendMessage("bot", "Microphone access was denied or is unavailable.");
//   }
// });
