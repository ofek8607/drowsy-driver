import { useState } from "react";
import SignIn from "./components/SignIn";

export default function App() {
  const [user, setUser] = useState(null);

  if (!user) {
    return <SignIn onAuthSuccess={setUser} />;
  }

  return (
    <div style={{ maxWidth: "420px", margin: "60px auto", fontFamily: "sans-serif" }}>
      <h2>Connected: {user.username}</h2>
      <p>
        {user.created ? "משתמש חדש נוצר ב-MySQL" : "התחברות הצליחה"} (ID: {user.user_id})
      </p>
      <button onClick={() => setUser(null)}>Sign Out</button>
    </div>
  );
}