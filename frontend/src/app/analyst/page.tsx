"use client";

import {
  AlertTriangle,
  Bot,
  CheckCircle2,
  Send,
  Terminal,
  Wrench,
  XCircle,
} from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { MarkdownResponse } from "@/components/analyst/MarkdownResponse";
import { formatCurrency, formatPercent } from "@/lib/format";
import { api, apiCache } from "@/services/api";
import type {
  ChatMessage,
  PortfolioSummary,
  ToolExecutionTrace,
} from "@/types/api";

interface RichMessage extends ChatMessage {
  toolsInvoked?: ToolExecutionTrace[];
  model?: string;
  iterations?: number;
  disclaimer?: string;
}

const SUGGESTED_QUESTIONS = [
  "How is my portfolio performing?",
  "What is my biggest risk?",
  "Which sector has the highest allocation?",
  "What happens if the entire market falls by 10%?",
  "What happens if NVIDIA falls by 20%?",
  "Compare Apple and Microsoft in my portfolio.",
  "Explain maximum drawdown in simple terms.",
  "Is my portfolio diversified?",
];

const REGISTERED_TOOLS = [
  { name: "get_portfolio_summary", desc: "Market value, cost basis & return" },
  { name: "get_risk_metrics", desc: "Volatility (√252) & max drawdown" },
  { name: "get_sector_exposure", desc: "Sector weights & concentration" },
  { name: "run_stress_test", desc: "Market-wide & single-stock shocks" },
  { name: "compare_holdings", desc: "Return, vol, drawdown & correlation" },
];

export default function AnalystPage() {
  const [summary, setSummary] = useState<PortfolioSummary | null>(() =>
    apiCache.getSummary()
  );
  const [messages, setMessages] = useState<RichMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void api
      .getPortfolioSummary()
      .then(setSummary)
      .catch(() => {
        // Handled cleanly if backend is offline
      });
  }, []);

  const sendPrompt = async (question: string) => {
    const trimmed = question.trim();
    if (!trimmed || loading) return;

    const userMsg: RichMessage = { role: "user", content: trimmed };
    const nextHistory = [...messages, userMsg];
    setMessages(nextHistory);
    setInput("");
    setError(null);
    setLoading(true);

    try {
      const apiMessages: ChatMessage[] = nextHistory.map((m) => ({
        role: m.role,
        content: m.content,
      }));
      const res = await api.chatWithAnalyst(apiMessages);
      setMessages([
        ...nextHistory,
        {
          role: "assistant",
          content: res.reply,
          toolsInvoked: res.tools_invoked,
          model: res.model,
          iterations: res.iterations_used,
          disclaimer: res.disclaimer,
        },
      ]);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "DeepSeek AI Assistant is currently unavailable."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    void sendPrompt(input);
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <h1 className="text-lg font-semibold tracking-tight text-slate-100">
            PortfolioLens AI — Financial Research Assistant
          </h1>
          <p className="text-xs text-slate-400">
            Grounded in Python backend calculations and Neon PostgreSQL data via DeepSeek tool calling.
          </p>
        </div>
        <span className="inline-flex items-center gap-1.5 self-start sm:self-auto rounded-sm border border-[#2B3B55] bg-[#0F1522] px-2.5 py-1 text-[11px] font-medium text-slate-300">
          <Wrench className="h-3 w-3 text-teal-400" aria-hidden="true" />
          5 Approved Backend Tools
        </span>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        {/* Left Research Context Rail */}
        <aside className="lg:col-span-4 space-y-4">
          {summary && (
            <div className="rounded-md border border-[#1E293B] bg-[#0F1522] p-4 space-y-2.5">
              <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                Active Portfolio Context
              </p>
              <div className="flex items-baseline justify-between">
                <span className="text-xs text-slate-400">Market Value</span>
                <span className="font-numeric text-sm font-semibold text-slate-100">
                  {formatCurrency(summary.total_market_value)}
                </span>
              </div>
              <div className="flex items-baseline justify-between">
                <span className="text-xs text-slate-400">Total Return</span>
                <span
                  className={`font-numeric text-xs font-medium ${
                    summary.total_return_pct >= 0 ? "text-emerald-400" : "text-red-400"
                  }`}
                >
                  {formatPercent(summary.total_return_pct, true)}
                </span>
              </div>
              <div className="flex items-baseline justify-between">
                <span className="text-xs text-slate-400">1Y Volatility / Max DD</span>
                <span className="font-numeric text-xs text-slate-200">
                  {formatPercent(summary.annualized_volatility_pct)} /{" "}
                  {formatPercent(summary.max_drawdown_pct)}
                </span>
              </div>
            </div>
          )}

          <div className="rounded-md border border-[#1E293B] bg-[#0F1522] p-4 space-y-2.5">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              Suggested Research Prompts
            </p>
            <div className="flex flex-col gap-1.5">
              {SUGGESTED_QUESTIONS.map((q) => (
                <button
                  key={q}
                  type="button"
                  disabled={loading}
                  onClick={() => void sendPrompt(q)}
                  className="text-left rounded-md border border-[#1E293B] bg-[#090D16] px-3 py-2 text-xs text-slate-300 hover:border-teal-500/40 hover:text-slate-100 disabled:opacity-50 transition-colors cursor-pointer"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>

          <div className="rounded-md border border-[#1E293B] bg-[#0B101B] p-4 space-y-2">
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">
              Server-Side Analytical Tools
            </p>
            <ul className="space-y-1.5">
              {REGISTERED_TOOLS.map((tool) => (
                <li key={tool.name} className="text-[11px]">
                  <span className="font-numeric text-teal-300">{tool.name}</span>
                  <span className="text-slate-500"> — {tool.desc}</span>
                </li>
              ))}
            </ul>
          </div>
        </aside>

        {/* Conversation Workspace */}
        <section className="lg:col-span-8 rounded-md border border-[#1E293B] bg-[#0F1522] flex flex-col min-h-[540px] max-h-[75vh]">
          <div className="flex-1 overflow-y-auto p-5 space-y-4">
            {messages.length === 0 && (
              <div className="py-12 px-4 text-center max-w-lg mx-auto space-y-3">
                <div className="h-10 w-10 mx-auto rounded-md border border-teal-500/30 bg-teal-500/10 flex items-center justify-center">
                  <Bot className="h-5 w-5 text-teal-400" aria-hidden="true" />
                </div>
                <h2 className="text-sm font-semibold text-slate-100">
                  Ask a Portfolio or Risk Question
                </h2>
                <p className="text-xs text-slate-400 leading-relaxed">
                  Select a prompt from the left rail or enter your own question below. Numerical answers are fetched by invoking backend Python analytics tools rather than guessing.
                </p>
              </div>
            )}

            {messages.map((msg, idx) => (
              <div
                key={idx}
                className={`flex flex-col ${
                  msg.role === "user" ? "items-end" : "items-start"
                }`}
              >
                <div
                  className={`max-w-[92%] rounded-md px-4 py-3 text-xs leading-relaxed ${
                    msg.role === "user"
                      ? "bg-[#162235] border border-[#2B3B55] text-slate-100"
                      : "bg-[#090D16] border border-[#1E293B] text-slate-200 w-full"
                  }`}
                >
                  {msg.role === "assistant" && msg.toolsInvoked && msg.toolsInvoked.length > 0 && (
                    <div className="mb-3 pb-2.5 border-b border-[#1E293B] space-y-1.5">
                      <p className="text-[10px] font-semibold uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
                        <Terminal className="h-3 w-3 text-teal-400" aria-hidden="true" />
                        Backend Tool Execution ({msg.toolsInvoked.length})
                      </p>
                      <div className="flex flex-wrap gap-1.5">
                        {msg.toolsInvoked.map((trace, tIdx) => (
                          <span
                            key={tIdx}
                            className={`inline-flex items-center gap-1 rounded-sm border px-2 py-0.5 text-[11px] font-numeric ${
                              trace.status === "success"
                                ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                                : "border-red-500/30 bg-red-500/10 text-red-300"
                            }`}
                          >
                            {trace.status === "success" ? (
                              <CheckCircle2 className="h-3 w-3 shrink-0" />
                            ) : (
                              <XCircle className="h-3 w-3 shrink-0" />
                            )}
                            <span>{trace.tool_name}</span>
                            <span className="text-slate-400">· {trace.summary}</span>
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {msg.role === "assistant" ? (
                    <MarkdownResponse content={msg.content} />
                  ) : (
                    <div className="whitespace-pre-wrap">{msg.content}</div>
                  )}

                  {msg.role === "assistant" && msg.disclaimer && (
                    <p className="mt-3 pt-2 border-t border-[#1E293B] text-[10px] text-slate-500">
                      {msg.model} · {msg.iterations} step(s) · {msg.disclaimer}
                    </p>
                  )}
                </div>
              </div>
            ))}

            {loading && (
              <div className="rounded-md border border-[#1E293B] bg-[#090D16] px-4 py-3 text-xs text-teal-300 flex items-center gap-2">
                <span className="h-2 w-2 rounded-full bg-teal-400 animate-pulse" />
                Invoking backend financial tools and generating analysis via DeepSeek...
              </div>
            )}

            {error && (
              <div
                role="alert"
                className="rounded-md border border-amber-500/30 bg-amber-950/20 px-4 py-3 text-xs text-amber-200 flex items-start gap-2.5"
              >
                <AlertTriangle className="h-4 w-4 text-amber-400 shrink-0 mt-0.5" />
                <div>
                  <p className="font-medium">AI Analyst Unavailable</p>
                  <p className="text-amber-300/80 mt-0.5">{error}</p>
                </div>
              </div>
            )}
          </div>

          <form
            onSubmit={handleSubmit}
            className="border-t border-[#1E293B] p-3.5 bg-[#0B101B] flex items-center gap-2.5"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              disabled={loading}
              placeholder="Ask about portfolio return, volatility, sector risk, or stress tests..."
              aria-label="Ask PortfolioLens AI"
              className="flex-1 rounded-md border border-[#2B3B55] bg-[#090D16] px-3.5 py-2 text-xs text-slate-100 placeholder:text-slate-500 focus:border-teal-500 focus:outline-none disabled:opacity-50"
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="inline-flex items-center gap-1.5 rounded-md bg-teal-600 px-3.5 py-2 text-xs font-medium text-white hover:bg-teal-500 disabled:opacity-50 focus-visible:outline-2 focus-visible:outline-teal-400 transition-colors cursor-pointer"
            >
              <Send className="h-3.5 w-3.5" aria-hidden="true" />
              Ask
            </button>
          </form>
        </section>
      </div>
    </div>
  );
}
