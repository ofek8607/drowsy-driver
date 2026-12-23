import { useState } from "react";
import { authenticateOverWs } from "../ws/authSocket";

export default function SignIn({ onAuthSuccess }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setStatus("");
    setLoading(true);

    try {
      const res = await authenticateOverWs(username.trim(), password);
      onAuthSuccess(res);
    } catch (err) {
      if (err.message === "BAD_CREDENTIALS") {
        setStatus("סיסמה שגויה למשתמש קיים.");
      } else if (err.message === "MISSING_FIELDS") {
        setStatus("יש למלא שם משתמש וסיסמה.");
      } else {
        setStatus(err.message || "connection lost");
      }
    } finally {
      setLoading(false);
    }
  }

  return (
    <form
      onSubmit={handleSubmit}
      style={{
        display: "flex",
        flexDirection: "column",
        gap: "12px",
        maxWidth: "340px",
        margin: "60px auto",
        fontFamily: "sans-serif",
      }}
    >
      <h2>Sign In</h2>
      <input
        type="text"
        placeholder="Username"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
        required
      />
      <input
        type="password"
        placeholder="Password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        required
      />
      <button type="submit" disabled={loading}>
        {loading ? "Connecting..." : "Continue"}
      </button>
      {status && <p style={{ color: "crimson", margin: 0 }}>{status}</p>}
    </form>
  );
}