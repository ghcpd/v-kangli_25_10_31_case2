const presenceEl = document.getElementById("presence");
const statusEl = document.getElementById("sync-status");
const editorEl = document.getElementById("editor");

let socket;
let debounceTimer;
let suppressInput = false;
let latestServerTimestamp = 0;

const DEBOUNCE_INTERVAL_MS = 400;

function updatePresence(count) {
    presenceEl.textContent = `Currently online: ${count}`;
}

function setStatus(text) {
    statusEl.textContent = text;
}

function applyRemoteUpdate(content, timestamp) {
    const numericTimestamp = Number(timestamp) || 0;
    if (numericTimestamp < latestServerTimestamp) {
        return;
    }

    latestServerTimestamp = numericTimestamp;
    if (editorEl.value === content) {
        setStatus("Synced");
        return;
    }

    const isFocused = document.activeElement === editorEl;
    const selectionStart = editorEl.selectionStart;
    const selectionEnd = editorEl.selectionEnd;

    suppressInput = true;
    editorEl.value = content;
    if (isFocused) {
        const safeStart = Math.min(content.length, selectionStart ?? content.length);
        const safeEnd = Math.min(content.length, selectionEnd ?? content.length);
        editorEl.selectionStart = safeStart;
        editorEl.selectionEnd = safeEnd;
    }
    suppressInput = false;

    setStatus("Synced");
}

function sendDocumentUpdate() {
    if (!socket || socket.readyState !== WebSocket.OPEN) {
        return;
    }
    const timestamp = Date.now();
    latestServerTimestamp = Math.max(latestServerTimestamp, timestamp);

    socket.send(
        JSON.stringify({
            content: editorEl.value,
            timestamp,
        })
    );
    setStatus("Syncing...");
}

function scheduleUpdate() {
    if (suppressInput) {
        return;
    }
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(sendDocumentUpdate, DEBOUNCE_INTERVAL_MS);
    setStatus("Pending sync...");
}

function connectSocket() {
    const protocol = window.location.protocol === "https:" ? "wss" : "ws";
    const wsUrl = `${protocol}://${window.location.host}/ws`;
    socket = new WebSocket(wsUrl);

    socket.addEventListener("open", () => {
        setStatus("Connected");
    });

    socket.addEventListener("message", (event) => {
        let payload;
        try {
            payload = JSON.parse(event.data);
        } catch (error) {
            console.warn("Failed to parse message", error);
            return;
        }

        switch (payload.type) {
            case "initial_state": {
                const { content, timestamp, users } = payload;
                latestServerTimestamp = Number(timestamp) || 0;
                suppressInput = true;
                editorEl.value = content ?? "";
                suppressInput = false;
                updatePresence(Number(users) || 0);
                setStatus("Synced");
                break;
            }
            case "document_update": {
                applyRemoteUpdate(payload.content ?? "", payload.timestamp ?? 0);
                break;
            }
            case "presence": {
                updatePresence(Number(payload.users) || 0);
                break;
            }
            case "error": {
                console.warn("Server error", payload.detail);
                setStatus(`Error: ${payload.detail}`);
                break;
            }
            default:
                console.warn("Unhandled message type", payload);
        }
    });

    socket.addEventListener("close", () => {
        setStatus("Disconnected - retrying...");
        updatePresence(0);
        setTimeout(connectSocket, 1500);
    });

    socket.addEventListener("error", () => {
        setStatus("Connection issue");
    });
}

editorEl.addEventListener("input", scheduleUpdate);

connectSocket();
