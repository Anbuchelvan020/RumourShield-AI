import { useState } from "react";
import { api } from "../api.js";

export default function Login({ onAuth }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");

  async function submit(e) {
    e.preventDefault();
    setErr("");
    try {
      const t = await (mode === "login" ? api.login : api.register)(email, password);
      onAuth(t.access_token, t.role);
    } catch (x) { setErr(x.message); }
  }

  return (
    <form className="card narrow" onSubmit={submit}>
      <h1>{mode === "login" ? "Sign in" : "Create account"}</h1>
      <label className="f" htmlFor="em">Email</label>
      <input id="em" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
      <label className="f" htmlFor="pw">Password (8+ characters)</label>
      <input id="pw" type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} />
      <button className="go" type="submit">{mode === "login" ? "Sign in" : "Register"}</button>
      {err && <p className="err" role="alert">{err}</p>}
      <p className="hint">
        {mode === "login" ? "New here? " : "Have an account? "}
        <button type="button" className="link" onClick={() => setMode(mode === "login" ? "register" : "login")}>{mode === "login" ? "Create an account" : "Sign in"}</button>
      </p>
    </form>
  );
}
