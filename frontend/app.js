const editor = document.getElementById("editor");
const presence = document.getElementById("presence");
const statusIndicator = document.getElementById("status-indicator");
const statusText = document.getElementById("status-text");

let socket;
let debounceTimer;
let localVersion = 0;
let applyingRemoteUpdate = false;

const DEBOUNCE_MS = 400;

function setStatus(connected) {
  if (connected) {
    statusIndicator.classList.remove("offline");
    statusIndicator.classList.add("online");
    statusText.textContent = "Connected";
  } else {
    statusIndicator.classList.remove("online");
    statusIndicator.classList.add("offline");
    statusText.textContent = "Disconnected";
  }
}

function scheduleSync() {
  if (!socket || socket.readyState !== WebSocket.OPEN) {
    return;
  }

  if (debounceTimer) {
    clearTimeout(debounceTimer);
  }

  debounceTimer = setTimeout(() => {
    const payload = {
      type: "update",
      content: editor.value,
    };
    socket.send(JSON.stringify(payload));
  }, DEBOUNCE_MS);
}

editor.addEventListener("input", () => {
  if (applyingRemoteUpdate) {
    return;
  }
  scheduleSync();
});

function connect() {
  const protocol = window.location.protocol === "https:" ? "wss" : "ws";
  socket = new WebSocket(`${protocol}://${window.location.host}/ws/document`);

  socket.addEventListener("open", () => setStatus(true));

  socket.addEventListener("close", () => {
    setStatus(false);
    if (debounceTimer) {
      clearTimeout(debounceTimer);
    }
    setTimeout(connect, 1000);
  });

  socket.addEventListener("message", (event) => {
    const payload = JSON.parse(event.data);

    if (payload.type === "document") {
      const { content, version } = payload;
      if (version >= localVersion) {
        localVersion = version;
        if (editor.value !== content) {
          const selectionStart = editor.selectionStart;
          const selectionEnd = editor.selectionEnd;
          applyingRemoteUpdate = true;
          editor.value = content;

          if (document.activeElement === editor) {
            const caret = Math.min(content.length, selectionEnd);
            editor.selectionStart = caret;
            editor.selectionEnd = caret;
          }
          applyingRemoteUpdate = false;
        }
      }
      return;
    }

    if (payload.type === "presence") {
      presence.textContent = `Currently online: ${payload.count}`;
      return;
    }

    if (payload.type === "error") {
      console.error("Server error:", payload.message);
    }
  });
}

connect();
