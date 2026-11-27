import { useState } from "react";
import { api } from "../api.js";

const LANGS = [["auto", "Auto-detect"], ["Tamil", "தமிழ்"], ["English", "English"], ["Hindi", "हिन्दी"], ["Tanglish", "Tanglish"]];
const PLATFORMS = ["WhatsApp", "Instagram", "Telegram", "Facebook"];
const SAMPLES = [
  ["English", "Tomorrow morning 500 rupee notes will be banned by the government. Exchange all your notes today!"],
  ["தமிழ்", "நாளை முதல் 500 ரூபாய் நோட்டு செல்லாது! எல்லோருக்கும் ஷேர் பண்ணுங்க"],
  ["Tanglish", "Naalai 500 rupee note ban pannitaanga, ellarukkum forward pannunga da"],
  ["Health claim", "Drinking warm lemon water at 6am dissolves all kidney stones in 3 days"],
];
const LABEL = { false: "False", verified: "Verified", unverified: "Unverified" };

export default function Checker() {
  const [mode, setMode] = useState("text");
  const [text, setText] = useState("");
  const [file, setFile] = useState(null);
  const [lang, setLang] = useState("auto");
  const [platform, setPlatform] = useState("WhatsApp");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);

  async function submit() {
    setError(""); setResult(null);
    if (mode === "text" && text.trim().length < 3) return setError("Paste a message first.");
    if (mode === "image" && !file) return setError("Choose an image first.");
    setBusy(true);
    try {
      setResult(mode === "image" ? await api.checkImage(file, platform) : await api.checkText(text, platform, lang));
    } catch (e) { setError(e.message); }
    setBusy(false);
  }

  return (
    <div className="grid">
      <section className="card">
        <h1>Don’t forward the rumour. Verify first.</h1>
        <div className="chips">
          {["text", "image"].map((m) => (
            <button key={m} className={"chip" + (mode === m ? " on" : "")} onClick={() => setMode(m)}>{m === "text" ? "Text" : "Image"}</button>
          ))}
        </div>
        {mode === "text" ? (
          <>
            <label className="f" htmlFor="claim">Forwarded message</label>
            <textarea id="claim" value={text} onChange={(e) => setText(e.target.value)} placeholder="Paste the message you received" />
            <div className="samples">Try:{SAMPLES.map(([l, s]) => <button key={l} onClick={() => setText(s)}>{l}</button>)}</div>
            <label className="f">Language</label>
            <div className="chips">{LANGS.map(([v, l]) => <button key={v} className={"chip" + (lang === v ? " on" : "")} onClick={() => setLang(v)}>{l}</button>)}</div>
          </>
        ) : (
          <>
            <label className="f" htmlFor="img">Screenshot or photo</label>
            <input id="img" type="file" accept="image/*" onChange={(e) => setFile(e.target.files[0] || null)} />
            <p className="hint">Text is read with OCR (needs the AI extras on the server) and the image fingerprint is compared with earlier reports.</p>
          </>
        )}
        <label className="f">Where did you get it?</label>
        <div className="chips">{PLATFORMS.map((p) => <button key={p} className={"chip" + (platform === p ? " on" : "")} onClick={() => setPlatform(p)}>{p}</button>)}</div>
        <button className="go" disabled={busy} onClick={submit}>{busy ? "Checking…" : "Verify this claim"}</button>
        {error && <p className="err" role="alert">{error}</p>}
      </section>

      <section className="card" aria-live="polite">
        <h2>Verification report</h2>
        {!result && <p className="hint">Your result will appear here.</p>}
        {result && (
          <div className={"verdict " + result.verdict}>
            <div className="stamp">{LABEL[result.verdict]}</div>
            {result.early_warning && <p className="pill warn">Early warning: this claim is spreading fast</p>}
            <dl>
              <dt>Claim</dt><dd>{result.title}</dd>
              <dt>Language</dt><dd>{result.language}</dd>
              <dt>Reports</dt><dd>{result.report_count}</dd>
              <dt>Summary</dt><dd>{result.summary}</dd>
              {result.extracted_text && (<><dt>Text in image</dt><dd>{result.extracted_text}</dd></>)}
              {result.image_matches > 0 && (<><dt>Image seen</dt><dd>{result.image_matches} earlier time(s)</dd></>)}
            </dl>
            {result.evidence.length > 0 && (
              <div className="dna"><h3>Evidence</h3>
                {result.evidence.map((e, i) => (
                  <p key={i}>{e.url ? <a href={e.url} target="_blank" rel="noreferrer noopener">{e.source}</a> : e.source}{e.rating ? ` · ${e.rating}` : ""}{e.title ? ` · ${e.title}` : ""}</p>
                ))}
              </div>
            )}
            <div className="dna"><h3>Rumour DNA{result.matched_existing ? ": matches a known claim" : ": first time seen"}</h3>
              {result.variants.map((v, i) => (
                <div className="var" key={i}><span className="l">{v.language}</span><span className="t">{v.text}</span><b>{v.similarity}%</b></div>
              ))}
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
