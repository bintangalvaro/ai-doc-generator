"use client";
import { useState, useEffect, useCallback } from "react";

const DOC_TYPES = [
  { id: "api_reference", name: "API Reference", icon: "📄", color: "#3b82f6", model: "MiMo V2.5 Pro" },
  { id: "guide", name: "Developer Guide", icon: "📘", color: "#22c55e", model: "MiMo V2.5 Pro" },
  { id: "docstring", name: "Docstring Writer", icon: "✏️", color: "#a855f7", model: "DeepSeek V3" },
  { id: "review", name: "Quality Reviewer", icon: "🔍", color: "#f59e0b", model: "Claude Sonnet" },
];

const SAMPLE_PROJECTS = [
  { name: "acme-api", lang: "Python", files: 42, entities: 156 },
  { name: "web-dashboard", lang: "TypeScript", files: 28, entities: 89 },
  { name: "auth-service", lang: "Go", files: 15, entities: 45 },
  { name: "data-pipeline", lang: "Python", files: 31, entities: 112 },
  { name: "mobile-sdk", lang: "Rust", files: 19, entities: 67 },
];

const GENERATED_DOCS = [
  { type: "api_reference", title: "UserService API", lines: 245 },
  { type: "api_reference", title: "AuthMiddleware API", lines: 128 },
  { type: "guide", title: "Architecture Overview", lines: 380 },
  { type: "guide", title: "Setup & Installation", lines: 210 },
  { type: "docstring", title: "process_payment()", lines: 15 },
  { type: "docstring", title: "validate_token()", lines: 12 },
  { type: "docstring", title: "class RateLimiter", lines: 20 },
];

function ri(min: number, max: number) { return Math.floor(Math.random() * (max - min + 1)) + min; }

interface DocRun {
  id: string;
  project: string;
  lang: string;
  files: number;
  entities: number;
  docs: { type: string; title: string; lines: number; tokens: number }[];
  status: "running" | "completed";
  totalTokens: number;
  time: number;
  agentStatus: Record<string, "pending" | "running" | "completed">;
}

function genRun(): DocRun {
  const proj = SAMPLE_PROJECTS[ri(0, SAMPLE_PROJECTS.length - 1)];
  const id = Math.random().toString(36).slice(2, 8);
  const docs: DocRun["docs"] = [];
  const count = ri(3, 6);
  const shuffled = [...GENERATED_DOCS].sort(() => Math.random() - 0.5).slice(0, count);
  for (const d of shuffled) {
    docs.push({ ...d, tokens: ri(300, 2000) });
  }
  return {
    id, project: proj.name, lang: proj.lang, files: proj.files,
    entities: proj.entities, docs, status: "running", totalTokens: 0, time: 0,
    agentStatus: { api_reference: "pending", guide: "pending", docstring: "pending", review: "pending" },
  };
}

export default function Dashboard() {
  const [runs, setRuns] = useState<DocRun[]>([]);
  const [active, setActive] = useState<DocRun | null>(null);
  const [stats, setStats] = useState({ generations: 0, docsCreated: 0, entities: 0, avgTime: 0 });

  const simulate = useCallback(() => {
    const run = genRun();
    setActive(run);
    setRuns((p) => [run, ...p].slice(0, 8));
    const agents = ["api_reference", "guide", "docstring", "review"];
    agents.forEach((a, i) => {
      setTimeout(() => setActive((p) => (p && p.id === run.id ? { ...p, agentStatus: { ...p.agentStatus, [a]: "running" } } : p)), i * 1200 + 500);
      setTimeout(() => setActive((p) => {
        if (!p || p.id !== run.id) return p;
        const updated = { ...p, agentStatus: { ...p.agentStatus, [a]: "completed" as const }, totalTokens: p.totalTokens + ri(800, 3000) };
        const done = Object.values(updated.agentStatus).every((s) => s === "completed");
        if (done) {
          updated.status = "completed";
          updated.time = ri(4, 15);
          setStats((s) => ({
            generations: s.generations + 1,
            docsCreated: s.docsCreated + updated.docs.length,
            entities: s.entities + updated.entities,
            avgTime: Math.round(((s.avgTime * s.generations + updated.time) / (s.generations + 1)) * 10) / 10,
          }));
        }
        return updated;
      }), i * 1200 + ri(1500, 3500));
    });
  }, []);

  useEffect(() => { simulate(); const t = setInterval(simulate, 12000); return () => clearInterval(t); }, [simulate]);

  const typeColor = (t: string) => DOC_TYPES.find((d) => d.id === t)?.color || "#525252";

  return (
    <div style={{ maxWidth: 1200, margin: "0 auto", padding: "24px 16px" }}>
      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 32 }}>
        <div>
          <h1 style={{ fontSize: 28, fontWeight: 700, margin: 0, letterSpacing: -1 }}>AI Doc Generator</h1>
          <p style={{ color: "#737373", margin: "4px 0 0", fontSize: 14 }}>Multi-Agent Documentation Pipeline</p>
        </div>
        <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
          <span style={{ width: 8, height: 8, borderRadius: "50%", background: "#22c55e", display: "inline-block" }} />
          <span style={{ fontSize: 13, color: "#737373" }}>Live</span>
        </div>
      </div>

      {/* Stats */}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12, marginBottom: 24 }}>
        {[
          { l: "Generations", v: stats.generations },
          { l: "Docs Created", v: stats.docsCreated },
          { l: "Entities Scanned", v: stats.entities },
          { l: "Avg Time (s)", v: stats.avgTime },
        ].map((m) => (
          <div key={m.l} style={{ background: "#171717", borderRadius: 12, padding: "16px 20px", border: "1px solid #262626" }}>
            <div style={{ fontSize: 12, color: "#737373", marginBottom: 4 }}>{m.l}</div>
            <div style={{ fontSize: 24, fontWeight: 700 }}>{m.v}</div>
          </div>
        ))}
      </div>

      {/* Agents */}
      <div style={{ background: "#171717", borderRadius: 12, padding: 20, border: "1px solid #262626", marginBottom: 24 }}>
        <h2 style={{ fontSize: 16, fontWeight: 600, margin: "0 0 16px" }}>Doc Agents</h2>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12 }}>
          {DOC_TYPES.map((c) => {
            const st = active?.agentStatus[c.id] || "pending";
            return (
              <div key={c.id} style={{ background: "#0a0a0a", borderRadius: 10, padding: 16, border: `1px solid ${st === "running" ? c.color : "#262626"}`, transition: "border-color 0.3s" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
                  <span style={{ fontSize: 24 }}>{c.icon}</span>
                  <span style={{ width: 8, height: 8, borderRadius: "50%", background: { pending: "#525252", running: "#facc15", completed: "#22c55e" }[st], display: "inline-block", boxShadow: st === "running" ? "0 0 8px #facc15" : "none" }} />
                </div>
                <div style={{ fontSize: 14, fontWeight: 600, marginBottom: 2 }}>{c.name}</div>
                <div style={{ fontSize: 11, color: "#737373" }}>{c.model}</div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Current Generation */}
      {active && (
        <div style={{ background: "#171717", borderRadius: 12, padding: 20, border: "1px solid #262626", marginBottom: 24 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 16 }}>
            <h2 style={{ fontSize: 16, fontWeight: 600, margin: 0 }}>Current Generation</h2>
            <span style={{ fontSize: 12, color: active.status === "completed" ? "#22c55e" : "#facc15", fontWeight: 600 }}>
              {active.status === "completed" ? "✓ COMPLETED" : "● GENERATING"}
            </span>
          </div>
          <div style={{ fontSize: 14, color: "#a3a3a3", marginBottom: 16, padding: "10px 14px", background: "#0a0a0a", borderRadius: 8, borderLeft: "3px solid #3b82f6" }}>
            {active.project} — {active.lang} ({active.files} files, {active.entities} entities)
          </div>
          {active.docs.length > 0 && (
            <div style={{ display: "flex", flexDirection: "column", gap: 6, marginBottom: 12 }}>
              {active.docs.map((doc, i) => (
                <div key={i} style={{ display: "flex", alignItems: "center", gap: 10, padding: "6px 12px", background: "#0a0a0a", borderRadius: 6, fontSize: 12 }}>
                  <span style={{ width: 8, height: 8, borderRadius: "50%", background: typeColor(doc.type), flexShrink: 0 }} />
                  <span style={{ color: "#a3a3a3", flex: 1 }}><b>{doc.title}</b> — {doc.lines} lines</span>
                  <span style={{ color: "#525252", fontSize: 11 }}>{doc.tokens.toLocaleString()} tokens</span>
                </div>
              ))}
            </div>
          )}
          <div style={{ fontSize: 13, color: "#737373", textAlign: "right" }}>
            {active.totalTokens.toLocaleString()} tokens{active.time > 0 && ` · ${active.time}s`}
          </div>
        </div>
      )}

      {/* History */}
      <div style={{ background: "#171717", borderRadius: 12, padding: 20, border: "1px solid #262626" }}>
        <h2 style={{ fontSize: 16, fontWeight: 600, margin: "0 0 16px" }}>Generation History</h2>
        {runs.length === 0 ? (
          <div style={{ color: "#525252", fontSize: 14, textAlign: "center", padding: 20 }}>Waiting for first project...</div>
        ) : (
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {runs.map((r) => (
              <div key={r.id} style={{ display: "flex", alignItems: "center", gap: 12, padding: "10px 14px", background: "#0a0a0a", borderRadius: 8, fontSize: 13 }}>
                <span style={{ width: 8, height: 8, borderRadius: "50%", background: r.status === "completed" ? "#22c55e" : "#facc15", flexShrink: 0 }} />
                <span style={{ flex: 1, color: "#a3a3a3", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{r.project} — {r.lang}</span>
                <span style={{ color: "#737373", fontSize: 12 }}>{r.docs.length} docs</span>
                <span style={{ color: "#525252", fontSize: 11 }}>{r.id}</span>
              </div>
            ))}
          </div>
        )}
      </div>

      <div style={{ marginTop: 24, textAlign: "center", fontSize: 12, color: "#404040" }}>
        Powered by Xiaomi MiMo V2.5 · Multi-Agent Documentation Pipeline
      </div>
    </div>
  );
}
