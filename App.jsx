import { useEffect, useState } from "react";
import { auth } from "./api.js";
import Checker from "./components/Checker.jsx";
import Watch from "./components/Watch.jsx";
import Login from "./components/Login.jsx";
import Admin from "./components/Admin.jsx";

const TABS = [["check", "Check a claim"], ["watch", "Early warning"]];

export default function App() {
  const [tab, setTab] = useState("check");
  const [role, setRole] = useState(auth.role);
  const [dark, setDark] = useState(() => window.matchMedia?.("(prefers-color-scheme: dark)").matches);

  useEffect(() => { document.documentElement.dataset.theme = dark ? "dark" : "light"; }, [dark]);

  const onAuth = (token, r) => { auth.set(token, r); setRole(r); setTab(r === "moderator" ? "admin" : "check"); };
  const logout = () => { auth.clear(); setRole(""); setTab("check"); };

  return (
    <>
      <header className="nav">
        <div className="wrap navrow">
          <div className="brand">RumourShield AI</div>
          <nav>
            {TABS.map(([id, label]) => (
              <button key={id} className={tab === id ? "on" : ""} onClick={() => setTab(id)}>{label}</button>
            ))}
            {role === "moderator" && <button className={tab === "admin" ? "on" : ""} onClick={() => setTab("admin")}>Moderation</button>}
            {role ? <button onClick={logout}>Sign out</button>
                   : <button className={tab === "login" ? "on" : ""} onClick={() => setTab("login")}>Sign in</button>}
          </nav>
          <button className="theme" onClick={() => setDark(!dark)}>{dark ? "Light" : "Dark"}</button>
        </div>
      </header>
      <main className="wrap">
        {tab === "check" && <Checker />}
        {tab === "watch" && <Watch />}
        {tab === "login" && <Login onAuth={onAuth} />}
        {tab === "admin" && role === "moderator" && <Admin />}
      </main>
      <footer className="wrap foot">RumourShield AI · SIH 2026 prototype. Verdicts depend on trusted sources and moderator review.</footer>
    </>
  );
}
