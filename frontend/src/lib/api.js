import axios from "axios";

// The backend serves its routes at the ROOT (e.g. /epic/status) — there is
// no /api prefix anywhere on it. This instance used to append /api, so every
// demo call 404'd and the consoles stayed blank. The base stays at the root.
const BACKEND_URL =
  process.env.REACT_APP_BACKEND_URL || "http://127.0.0.1:8000";
export const API = BACKEND_URL;

export const api = axios.create({
  baseURL: API,
  headers: { "Content-Type": "application/json" },
  timeout: 60000,
});

export const MODELS = [
  { provider: "anthropic", model: "claude-sonnet-4-6", label: "ANTHROPIC · CLAUDE SONNET 4.6" },
  { provider: "openai", model: "gpt-5", label: "OPENAI · GPT-5" },
  { provider: "gemini", model: "gemini-3.1-pro-preview", label: "GOOGLE · GEMINI 3.1 PRO" },
  { provider: "anthropic", model: "claude-haiku-4-5-20251001", label: "ANTHROPIC · HAIKU 4.5" },
  { provider: "openai", model: "gpt-5-mini", label: "OPENAI · GPT-5 MINI" },
];
