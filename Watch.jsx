import { useEffect, useState } from "react";
import { api } from "../api.js";

export function Spark({ data }) {
  const max = Math.max(1, ...data);
  return <div className="spark" aria-hidden="true">{data.map((n, i) => <i key={i} style={{ height: Math.max(3, (n / max) * 28) }} />)}</div>;
}

export default function Watch() {
  const [rows, setRows] = useState([]);
  const [stats, setStats] = useState(null);
  const [err, setErr] = useState("");

  const load = () => Promise.all([api.trending(), api.stats()]).then(([t, s]) => { setRows(t); setStats(s); }).catch((e) => setErr(e.message));
  useEffect(() => { load(); const id = setInterval(load, 15000); return () => clearInterval(id); }, []);

  const top = rows.find((r) => r.early_warning);
  return (
    <section>
      <h1>Early warning</h1>
      {err && <p className="err">{err}</p>}
      <div className={"alert" + (top ? "" : " calm")}>
        {top ? <><b>Rising fast:</b> “{top.title}” has {top.reports} reports and is growing. A moderator should review it.</> : "No claims are rising fast right now."}
      </div>
      {stats && (
        <div className="stats">
          <div className="card stat"><b>{stats.reports_today}</b><span>Reports today</span></div>
          <div className="card stat"><b>{stats.claims_watched}</b><span>Claims watched</span></div>
          <div className="card stat"><b>{stats.early_warnings}</b><span>Early warnings</span></div>
          <div className="card stat"><b>{stats.languages}</b><span>Languages seen</span></div>
        </div>
      )}
      <div className="card scroll">
        <table>
          <thead><tr><th>Claim</th><th>Reports</th><th>Last 8 hours</th><th>Languages</th><th>Status</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.claim_id} className={r.early_warning ? "warn-row" : ""}>
                <td>{r.title}</td><td>{r.reports}</td><td><Spark data={r.hourly} /></td><td>{r.languages.join(", ")}</td>
                <td><span className={"pill " + (r.early_warning ? "warn" : r.verdict)}>{r.early_warning ? "Early warning" : r.verdict}</span></td>
              </tr>
            ))}
            {!rows.length && <tr><td colSpan="5">No reports yet. Start the backend with SEED_DEMO=true to see sample data.</td></tr>}
          </tbody>
        </table>
      </div>
    </section>
  );
}
