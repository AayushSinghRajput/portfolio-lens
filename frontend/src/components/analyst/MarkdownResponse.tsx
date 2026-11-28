"use client";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export function MarkdownResponse({ content }: { content: string }) {
  return (
    <div className="text-xs leading-relaxed text-slate-200 space-y-2.5">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          h1: ({ children }) => (
            <h3 className="text-sm font-semibold tracking-tight text-slate-100 border-b border-[#1E293B] pb-1.5 mt-1 first:mt-0">
              {children}
            </h3>
          ),
          h2: ({ children }) => (
            <h4 className="text-xs font-semibold uppercase tracking-wider text-teal-300 mt-3 first:mt-0">
              {children}
            </h4>
          ),
          h3: ({ children }) => (
            <h5 className="text-xs font-semibold text-slate-200 mt-2.5 first:mt-0">
              {children}
            </h5>
          ),
          p: ({ children }) => (
            <p className="text-xs text-slate-200 leading-relaxed max-w-prose">
              {children}
            </p>
          ),
          strong: ({ children }) => (
            <strong className="font-semibold text-slate-100">{children}</strong>
          ),
          em: ({ children }) => (
            <em className="italic text-slate-400">{children}</em>
          ),
          ul: ({ children }) => (
            <ul className="list-disc pl-4 space-y-1.5 text-slate-200 marker:text-teal-400">
              {children}
            </ul>
          ),
          ol: ({ children }) => (
            <ol className="list-decimal pl-4 space-y-1.5 text-slate-200 marker:text-teal-400">
              {children}
            </ol>
          ),
          li: ({ children }) => <li className="leading-relaxed">{children}</li>,
          table: ({ children }) => (
            <div className="my-2 overflow-x-auto rounded-md border border-[#1E293B] bg-[#0B101B]">
              <table className="w-full text-left text-xs border-collapse">
                {children}
              </table>
            </div>
          ),
          thead: ({ children }) => (
            <thead className="bg-[#141C2B] text-slate-300 border-b border-[#1E293B]">
              {children}
            </thead>
          ),
          tbody: ({ children }) => (
            <tbody className="divide-y divide-[#1E293B]">{children}</tbody>
          ),
          tr: ({ children }) => (
            <tr className="hover:bg-[#141C2B]/50 transition-colors">{children}</tr>
          ),
          th: ({ children }) => (
            <th className="py-2 px-3 font-medium text-[11px] uppercase tracking-wider text-slate-400">
              {children}
            </th>
          ),
          td: ({ children }) => (
            <td className="py-2 px-3 font-numeric text-slate-200 whitespace-nowrap">
              {children}
            </td>
          ),
          code: ({ children }) => (
            <code className="font-numeric rounded-sm bg-[#141C2B] border border-[#1E293B] px-1.5 py-0.5 text-[11px] text-teal-300">
              {children}
            </code>
          ),
          blockquote: ({ children }) => (
            <blockquote className="border-l-2 border-teal-500/60 pl-3 text-slate-300 italic">
              {children}
            </blockquote>
          ),
          hr: () => <hr className="border-[#1E293B] my-2" />,
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
