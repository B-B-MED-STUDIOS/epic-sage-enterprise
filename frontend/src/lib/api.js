import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
export const API = `${BACKEND_URL}/api`;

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
