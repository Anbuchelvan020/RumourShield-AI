import { useEffect, useState } from "react";
import { api } from "../api.js";
import { Spark } from "./Watch.jsx";

export default function Admin() {
  const [rows, setRows] = useState([]);
  const [notes, setNotes] = useState({});
  const [msg, setMsg] = useState("");

  const load = () => api.queue().then(setRows).catch((e) => setMsg(e.message));
  useEffect(() => { load(); }, []);

  async function decide(id, verdict) {
    setMsg("");
    try { await api.setVerdict(id, verdict, notes[id] || ""); await load(); }
    catch (e) { setMsg(e.message); }
  }

  return (
    <section>
      <h1>Moderation queue</h1>
      <p className="hint">Unverified claims, early warnings first. Add a short reason with the source before marking a claim false or verified.</p>
      {msg && <p className="err" role="alert">{msg}</p>}
      <div className="card scroll">
        <table>
          <thead><tr><th>Claim</th><th>Reports</th><th>Trend</th><th>Reason / source</th><th>Decision</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.claim_id} className={r.early_warning ? "warn-row" : ""}>
                <td>{r.early_warning && <span className="pill warn">Rising</span>} {r.title}</td>
                <td>{r.reports}</td><td><Spark data={r.hourly} /></td>
                <td><input value={notes[r.claim_id] || ""} placeholder="e.g. PIB Fact Check, 25 Nov" onChange={(e) => setNotes({ ...notes, [r.claim_id]: e.target.value })} /></td>
                <td className="mod">
                  <button onClick={() => decide(r.claim_id, "false")}>False</button>
                  <button onClick={() => decide(r.claim_id, "verified")}>Verified</button>
                </td>
              </tr>
            ))}
            {!rows.length && <tr><td colSpan="5">Nothing waiting for review.</td></tr>}
          </tbody>
        </table>
      </div>
    </section>
  );
}
