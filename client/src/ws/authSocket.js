export function authenticateOverWs(username, password, url = "ws://localhost:8765") {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(url);
    let settled = false;

    ws.onopen = () => {
      ws.send(JSON.stringify({ type: "auth", username, password }));
    };

    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        if (msg.type === "auth_ok") {
          settled = true;
          ws.close();
          resolve(msg);
        } else if (msg.type === "auth_error") {
          settled = true;
          ws.close();
          reject(new Error(msg.reason || "AUTH_FAILED"));
        }
      } catch {
        if (!settled) {
          settled = true;
          ws.close();
          reject(new Error("INVALID_SERVER_RESPONSE"));
        }
      }
    };

    ws.onerror = () => {
      if (!settled) {
        settled = true;
        reject(new Error("connection lost"));
      }
    };

    ws.onclose = () => {
      if (!settled) {
        settled = true;
        reject(new Error("connection lost"));
      }
    };
  });
}