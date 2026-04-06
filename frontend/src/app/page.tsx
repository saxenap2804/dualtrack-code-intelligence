"use client";

import { useMemo, useState } from "react";

type AnalyzeRepoResponse = {
  repo_name: string;
  repo_url: string;
  local_path: string;
  python_files: string[];
  total_python_files: number;
};

type RepoSearchResult = {
  type: string;
  file_path: string;
  name: string;
  class_name?: string;
  text: string;
};

type RepoSearchResponse = {
  repo_name: string;
  query: string;
  num_files: number;
  num_chunks: number;
  results: RepoSearchResult[];
};

type RepoChatResponse = {
  repo_name: string;
  question: string;
  answer: string;
  sources: RepoSearchResult[];
};

type SpecItem = {
  item_type: string;
  file_path: string;
  name: string;
  class_name?: string | null;
  parameters: string[];
  return_type?: string | null;
  is_async: boolean;
  complexity: number;
  docstring?: string | null;
};

type DocItem = {
  item_type: string;
  file_path: string;
  name: string;
  class_name?: string | null;
  content: string;
};

type GenerateResponse = {
  repo_name: string;
  specs: SpecItem[];
  docs: DocItem[];
};

type ValidationIssue = {
  field: string;
  expected?: string | null;
  actual?: string | null;
  message: string;
};

type ValidationItem = {
  item_type: string;
  file_path: string;
  name: string;
  class_name?: string | null;
  status: string;
  score: number;
  issues: ValidationIssue[];
};

type ValidationResponse = {
  repo_name: string;
  total_items: number;
  passed: number;
  warnings: number;
  failed: number;
  results: ValidationItem[];
};

type EvaluationMetrics = {
  total_items: number;
  avg_agreement: number;
  pass_rate: number;
  warnings: number;
  fails: number;
};

type EvaluationResponse = {
  repo_name: string;
  metrics: EvaluationMetrics;
};

type TabKey =
  | "search"
  | "chat"
  | "specs"
  | "docs"
  | "validation"
  | "evaluation";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
function CollapsibleCard({
  title,
  subtitle,
  badge,
  defaultOpen = false,
  children,
}: {
  title: string;
  subtitle?: string;
  badge?: React.ReactNode;
  defaultOpen?: boolean;
  children: React.ReactNode;
}) {
  const [open, setOpen] = useState(defaultOpen);

  return (
    <div className="border rounded-2xl bg-white shadow-sm overflow-hidden">
      <button
        onClick={() => setOpen((v) => !v)}
        className="w-full flex items-center justify-between gap-4 px-5 py-4 text-left hover:bg-gray-50"
      >
        <div className="min-w-0">
          <div className="flex items-center gap-3 flex-wrap">
            <h3 className="font-semibold text-sm md:text-base">{title}</h3>
            {badge}
          </div>
          {subtitle && <p className="text-xs text-gray-500 mt-1 break-all">{subtitle}</p>}
        </div>
        <span className="text-gray-500 text-lg">{open ? "−" : "+"}</span>
      </button>

      {open && <div className="px-5 pb-5">{children}</div>}
    </div>
  );
}

function MetricCard({
  label,
  value,
  tone = "neutral",
  icon,
}: {
  label: string;
  value: string | number;
  tone?: "neutral" | "good" | "warn" | "bad";
  icon?: string;
}) {
  const toneClass =
    tone === "good"
      ? "bg-green-50 border-green-200"
      : tone === "warn"
      ? "bg-yellow-50 border-yellow-200"
      : tone === "bad"
      ? "bg-red-50 border-red-200"
      : "bg-white border-gray-200";

  return (
    <div className={`rounded-2xl border p-4 shadow-sm ${toneClass}`}>
      <div className="flex items-center justify-between gap-3">
        <p className="text-sm text-gray-600">{label}</p>
        {icon && <span className="text-base">{icon}</span>}
      </div>
      <p className="text-2xl font-bold mt-2">{value}</p>
    </div>
  );
}

export default function Home() {
  const [activeTab, setActiveTab] = useState<TabKey>("search");

  const [repoUrl, setRepoUrl] = useState("");
  const [searchQuery, setSearchQuery] = useState("");
  const [chatQuestion, setChatQuestion] = useState("");

  const [loadingAnalyze, setLoadingAnalyze] = useState(false);
  const [loadingSearch, setLoadingSearch] = useState(false);
  const [loadingChat, setLoadingChat] = useState(false);
  const [loadingGenerate, setLoadingGenerate] = useState(false);
  const [loadingValidate, setLoadingValidate] = useState(false);
  const [loadingEvaluate, setLoadingEvaluate] = useState(false);

  const [error, setError] = useState("");

  const [analyzeResult, setAnalyzeResult] = useState<AnalyzeRepoResponse | null>(null);
  const [searchResult, setSearchResult] = useState<RepoSearchResponse | null>(null);
  const [chatResult, setChatResult] = useState<RepoChatResponse | null>(null);
  const [generateResult, setGenerateResult] = useState<GenerateResponse | null>(null);
  const [validationResult, setValidationResult] = useState<ValidationResponse | null>(null);
  const [evaluationResult, setEvaluationResult] = useState<EvaluationResponse | null>(null);

  const cleanChunkText = (text: string) =>
    text
      .split("\n")
      .filter(
        (line) =>
          !line.startsWith("File: ") &&
          !line.startsWith("Type: ") &&
          !line.startsWith("Name: ") &&
          !line.startsWith("Class: ")
      )
      .join("\n");

  const getValidationBadgeClass = (status: string) => {
    if (status === "pass") return "bg-green-100 text-green-700 border-green-200";
    if (status === "warning") return "bg-yellow-100 text-yellow-700 border-yellow-200";
    if (status === "fail") return "bg-red-100 text-red-700 border-red-200";
    return "bg-gray-100 text-gray-700 border-gray-200";
  };

  const stats = useMemo(() => {
    const totalFiles = analyzeResult?.total_python_files ?? 0;
    const searchChunks = searchResult?.num_chunks ?? 0;
    const passRate = evaluationResult?.metrics.pass_rate ?? 0;
    const agreement = evaluationResult?.metrics.avg_agreement ?? 0;
    const failCount = evaluationResult?.metrics.fails ?? 0;

    return [
      {
        label: "Total Files",
        value: totalFiles,
        icon: "📁",
        tone: "neutral" as const,
      },
      {
        label: "Search Chunks",
        value: searchChunks,
        icon: "🔎",
        tone: "neutral" as const,
      },
      {
        label: "Pass Rate",
        value: passRate,
        icon: "✅",
        tone: passRate >= 0.8 ? ("good" as const) : passRate >= 0.5 ? ("warn" as const) : ("bad" as const),
      },
      {
        label: "Agreement",
        value: agreement,
        icon: "🤝",
        tone: agreement >= 0.8 ? ("good" as const) : agreement >= 0.5 ? ("warn" as const) : ("bad" as const),
      },
      {
        label: "Fail Count",
        value: failCount,
        icon: "⚠️",
        tone: failCount === 0 ? ("good" as const) : failCount <= 5 ? ("warn" as const) : ("bad" as const),
      },
    ];
  }, [analyzeResult, searchResult, evaluationResult]);

  const handleAnalyzeRepo = async () => {
    setLoadingAnalyze(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE}/repo/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ repo_url: repoUrl }),
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Failed to analyze repository");

      setAnalyzeResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to analyze repository");
    } finally {
      setLoadingAnalyze(false);
    }
  };

  const handleGenerate = async () => {
    setLoadingGenerate(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE}/generate/repo`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ repo_url: repoUrl }),
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Failed to generate repo artifacts");

      setGenerateResult(data);
      setActiveTab("specs");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to generate repo artifacts");
    } finally {
      setLoadingGenerate(false);
    }
  };

  const handleValidate = async () => {
    setLoadingValidate(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE}/validate/repo`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ repo_url: repoUrl }),
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Failed to validate repo artifacts");

      setValidationResult(data);
      setActiveTab("validation");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to validate repo artifacts");
    } finally {
      setLoadingValidate(false);
    }
  };

  const handleEvaluate = async () => {
    setLoadingEvaluate(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE}/evaluate/repo`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ repo_url: repoUrl }),
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Failed to evaluate repository");

      setEvaluationResult(data);
      setActiveTab("evaluation");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to evaluate repository");
    } finally {
      setLoadingEvaluate(false);
    }
  };

  const handleSearch = async () => {
    setLoadingSearch(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE}/repo-search/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          repo_url: repoUrl,
          query: searchQuery,
          top_k: 5,
        }),
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Failed to search repository");

      setSearchResult(data);
      setActiveTab("search");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to search repository");
    } finally {
      setLoadingSearch(false);
    }
  };

  const handleChat = async () => {
    setLoadingChat(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE}/repo-chat/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          repo_url: repoUrl,
          question: chatQuestion,
          top_k: 5,
        }),
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Failed to chat with repository");

      setChatResult(data);
      setActiveTab("chat");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to chat with repository");
    } finally {
      setLoadingChat(false);
    }
  };

  const sidebarButtons = [
    { label: "Analyze", icon: "🧩", action: handleAnalyzeRepo, loading: loadingAnalyze },
    { label: "Generate", icon: "📝", action: handleGenerate, loading: loadingGenerate },
    { label: "Validate", icon: "🛡️", action: handleValidate, loading: loadingValidate },
    { label: "Evaluate", icon: "📊", action: handleEvaluate, loading: loadingEvaluate },
  ];

  const tabs: TabKey[] = ["search", "chat", "specs", "docs", "validation", "evaluation"];

  return (
    <main className="min-h-screen bg-gray-100 text-black flex">
      <aside className="hidden md:flex w-72 bg-white border-r px-6 py-8 flex-col">
        <div className="mb-8">
          <div className="flex items-center gap-3">
            <div className="h-11 w-11 rounded-2xl bg-black text-white flex items-center justify-center text-lg">
              ⚡
            </div>
            <div>
              <h1 className="text-xl font-bold">DualTrack</h1>
              <p className="text-sm text-gray-500">Code Intelligence Dashboard</p>
            </div>
          </div>
        </div>

        <div className="space-y-2">
          {sidebarButtons.map((item) => (
            <button
              key={item.label}
              onClick={item.action}
              disabled={!repoUrl.trim() || item.loading}
              className="w-full text-left px-4 py-3 rounded-2xl border border-transparent hover:bg-gray-50 hover:border-gray-200 disabled:opacity-50 transition"
            >
              <span className="mr-3">{item.icon}</span>
              {item.loading ? `${item.label}...` : item.label}
            </button>
          ))}
        </div>

        <div className="mt-8 rounded-2xl border bg-gray-50 p-4">
          <p className="text-sm font-semibold mb-2">Quick tips</p>
          <p className="text-xs text-gray-600 leading-5">
            Start with Analyze, then Generate or Search. Validation and Evaluation become more useful after generation.
          </p>
        </div>
      </aside>

      <div className="flex-1 flex flex-col min-w-0">
        <div className="bg-white border-b px-4 md:px-8 py-6">
          <div className="max-w-7xl mx-auto">
            <div className="mb-5">
              <h2 className="text-2xl md:text-3xl font-bold">LLM-Powered Code Intelligence</h2>
              <p className="text-gray-600 mt-1">
                Analyze repositories, search semantically, chat with code, generate specs and docs, and measure system quality.
              </p>
            </div>

            <div className="grid grid-cols-1 xl:grid-cols-[1fr_auto] gap-4 items-start">
              <input
                value={repoUrl}
                onChange={(e) => setRepoUrl(e.target.value)}
                placeholder="https://github.com/user/repository"
                className="border rounded-2xl px-5 py-4 w-full bg-gray-50 focus:bg-white outline-none"
              />

              <div className="flex gap-3 flex-wrap">
                <button
                  onClick={handleAnalyzeRepo}
                  disabled={loadingAnalyze || !repoUrl.trim()}
                  className="bg-black text-white px-5 py-3 rounded-2xl disabled:opacity-50"
                >
                  {loadingAnalyze ? "Analyzing..." : "Analyze Repo"}
                </button>
                <button
                  onClick={handleGenerate}
                  disabled={loadingGenerate || !repoUrl.trim()}
                  className="border bg-white px-5 py-3 rounded-2xl disabled:opacity-50"
                >
                  {loadingGenerate ? "Generating..." : "Generate"}
                </button>
                <button
                  onClick={handleValidate}
                  disabled={loadingValidate || !repoUrl.trim()}
                  className="border bg-white px-5 py-3 rounded-2xl disabled:opacity-50"
                >
                  {loadingValidate ? "Validating..." : "Validate"}
                </button>
                <button
                  onClick={handleEvaluate}
                  disabled={loadingEvaluate || !repoUrl.trim()}
                  className="border bg-white px-5 py-3 rounded-2xl disabled:opacity-50"
                >
                  {loadingEvaluate ? "Evaluating..." : "Evaluate"}
                </button>
              </div>
            </div>

            {error && (
              <div className="bg-red-100 border border-red-300 text-red-700 rounded-2xl p-4 mt-4">
                {error}
              </div>
            )}
          </div>
        </div>

        <div className="px-4 md:px-8 py-6">
          <div className="max-w-7xl mx-auto">
            <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-4">
              {stats.map((stat) => (
                <MetricCard
                  key={stat.label}
                  label={stat.label}
                  value={stat.value}
                  icon={stat.icon}
                  tone={stat.tone}
                />
              ))}
            </div>
          </div>
        </div>

        <div className="px-4 md:px-8">
          <div className="max-w-7xl mx-auto">
            <div className="flex gap-2 overflow-x-auto bg-white border rounded-2xl p-2 shadow-sm">
              {tabs.map((tab) => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab)}
                  className={`px-4 py-2 capitalize whitespace-nowrap rounded-xl transition ${
                    activeTab === tab
                      ? "bg-black text-white font-semibold"
                      : "text-gray-600 hover:bg-gray-100"
                  }`}
                >
                  {tab}
                </button>
              ))}
            </div>
          </div>
        </div>

        <div className="px-4 md:px-8 py-6 flex-1 overflow-y-auto">
          <div className="max-w-7xl mx-auto">
            {activeTab === "search" && (
              <div className="space-y-5">
                <div className="bg-white p-6 rounded-3xl shadow-sm border">
                  <h2 className="text-xl font-semibold mb-4">🔎 Search Repo</h2>

                  <div className="flex gap-3 flex-col lg:flex-row">
                    <input
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      placeholder="Try: authentication, session, cookies, proxy handling..."
                      className="border px-4 py-3 rounded-2xl w-full bg-gray-50"
                    />
                    <button
                      onClick={handleSearch}
                      disabled={loadingSearch || !repoUrl.trim() || !searchQuery.trim()}
                      className="bg-black text-white px-5 py-3 rounded-2xl disabled:opacity-50"
                    >
                      {loadingSearch ? "Searching..." : "Search"}
                    </button>
                  </div>
                </div>

                {searchResult ? (
                  <div className="space-y-4">
                    {searchResult.results.map((result, index) => (
                      <CollapsibleCard
                        key={`${result.file_path}-${result.name}-${index}`}
                        title={result.name}
                        subtitle={result.file_path}
                        badge={
                          <span className="text-xs px-2 py-1 rounded-full border bg-gray-100 text-gray-700 border-gray-200">
                            {result.type}
                          </span>
                        }
                        defaultOpen={index === 0}
                      >
                        <div className="space-y-2 text-sm">
                          {result.class_name && (
                            <div>
                              <span className="font-semibold">Class:</span>{" "}
                              <span className="font-mono">{result.class_name}</span>
                            </div>
                          )}
                          <div className="text-xs whitespace-pre-wrap bg-gray-50 border rounded-2xl p-4 overflow-x-auto">
                            {cleanChunkText(result.text)}
                          </div>
                        </div>
                      </CollapsibleCard>
                    ))}
                  </div>
                ) : (
                  <div className="bg-white border rounded-3xl p-8 text-gray-500">
                    No search results yet.
                  </div>
                )}
              </div>
            )}

            {activeTab === "chat" && (
              <div className="space-y-5">
                <div className="bg-white p-6 rounded-3xl shadow-sm border">
                  <h2 className="text-xl font-semibold mb-4">💬 Repo Chat</h2>

                  <div className="flex gap-3 flex-col lg:flex-row">
                    <input
                      value={chatQuestion}
                      onChange={(e) => setChatQuestion(e.target.value)}
                      placeholder="Ask a grounded question about the repository..."
                      className="border px-4 py-3 rounded-2xl w-full bg-gray-50"
                    />
                    <button
                      onClick={handleChat}
                      disabled={loadingChat || !repoUrl.trim() || !chatQuestion.trim()}
                      className="bg-black text-white px-5 py-3 rounded-2xl disabled:opacity-50"
                    >
                      {loadingChat ? "Thinking..." : "Ask"}
                    </button>
                  </div>
                </div>

                {chatResult ? (
                  <div className="space-y-5">
                    <div className="bg-white border rounded-3xl p-6 shadow-sm">
                      <h3 className="font-semibold mb-3">Answer</h3>
                      <div className="bg-gray-50 border rounded-2xl p-4 whitespace-pre-wrap text-sm">
                        {chatResult.answer}
                      </div>
                    </div>

                    <div className="bg-white border rounded-3xl p-6 shadow-sm">
                      <h3 className="font-semibold mb-4">Sources Used</h3>
                      <div className="space-y-4">
                        {chatResult.sources.map((result, index) => (
                          <CollapsibleCard
                            key={`${result.file_path}-${result.name}-${index}`}
                            title={result.name}
                            subtitle={result.file_path}
                            badge={
                              <span className="text-xs px-2 py-1 rounded-full border bg-gray-100 text-gray-700 border-gray-200">
                                {result.type}
                              </span>
                            }
                            defaultOpen={index === 0}
                          >
                            <div className="space-y-2 text-sm">
                              {result.class_name && (
                                <div>
                                  <span className="font-semibold">Class:</span>{" "}
                                  <span className="font-mono">{result.class_name}</span>
                                </div>
                              )}
                              <div className="text-xs whitespace-pre-wrap bg-gray-50 border rounded-2xl p-4 overflow-x-auto">
                                {cleanChunkText(result.text)}
                              </div>
                            </div>
                          </CollapsibleCard>
                        ))}
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="bg-white border rounded-3xl p-8 text-gray-500">
                    No chat answer yet.
                  </div>
                )}
              </div>
            )}

            {activeTab === "specs" && (
              <div className="space-y-5">
                <div className="bg-white border rounded-3xl p-6 shadow-sm">
                  <h2 className="text-xl font-semibold">🧾 Specs Output</h2>
                </div>

                {generateResult ? (
                  <div className="space-y-4">
                    {generateResult.specs.slice(0, 30).map((spec, index) => (
                      <CollapsibleCard
                        key={`${spec.file_path}-${spec.name}-${index}`}
                        title={spec.name}
                        subtitle={spec.file_path}
                        badge={
                          <span className="text-xs px-2 py-1 rounded-full border bg-blue-50 text-blue-700 border-blue-200">
                            {spec.item_type}
                          </span>
                        }
                        defaultOpen={index === 0}
                      >
                        <div className="grid md:grid-cols-2 gap-3 text-sm">
                          <div>
                            <span className="font-semibold">Parameters:</span>{" "}
                            {spec.parameters.join(", ") || "None"}
                          </div>
                          <div>
                            <span className="font-semibold">Return type:</span>{" "}
                            {spec.return_type || "None"}
                          </div>
                          <div>
                            <span className="font-semibold">Async:</span> {String(spec.is_async)}
                          </div>
                          <div>
                            <span className="font-semibold">Complexity:</span> {spec.complexity}
                          </div>
                          {spec.class_name && (
                            <div className="md:col-span-2">
                              <span className="font-semibold">Class:</span>{" "}
                              <span className="font-mono">{spec.class_name}</span>
                            </div>
                          )}
                        </div>

                        {spec.docstring && (
                          <div className="mt-4 text-xs whitespace-pre-wrap bg-gray-50 border rounded-2xl p-4">
                            {spec.docstring}
                          </div>
                        )}
                      </CollapsibleCard>
                    ))}
                  </div>
                ) : (
                  <div className="bg-white border rounded-3xl p-8 text-gray-500">
                    No specs generated yet.
                  </div>
                )}
              </div>
            )}

            {activeTab === "docs" && (
              <div className="space-y-5">
                <div className="bg-white border rounded-3xl p-6 shadow-sm">
                  <h2 className="text-xl font-semibold">📘 Docs Output</h2>
                </div>

                {generateResult ? (
                  <div className="space-y-4">
                    {generateResult.docs.slice(0, 30).map((doc, index) => (
                      <CollapsibleCard
                        key={`${doc.file_path}-${doc.name}-${index}`}
                        title={doc.name}
                        subtitle={doc.file_path}
                        badge={
                          <span className="text-xs px-2 py-1 rounded-full border bg-purple-50 text-purple-700 border-purple-200">
                            {doc.item_type}
                          </span>
                        }
                        defaultOpen={index === 0}
                      >
                        {doc.class_name && (
                          <div className="text-sm mb-3">
                            <span className="font-semibold">Class:</span>{" "}
                            <span className="font-mono">{doc.class_name}</span>
                          </div>
                        )}
                        <div className="text-sm whitespace-pre-wrap bg-gray-50 border rounded-2xl p-4">
                          {doc.content}
                        </div>
                      </CollapsibleCard>
                    ))}
                  </div>
                ) : (
                  <div className="bg-white border rounded-3xl p-8 text-gray-500">
                    No docs generated yet.
                  </div>
                )}
              </div>
            )}

            {activeTab === "validation" && (
              <div className="space-y-5">
                <div className="bg-white border rounded-3xl p-6 shadow-sm">
                  <h2 className="text-xl font-semibold">🛡️ Validation Report</h2>
                </div>

                {validationResult ? (
                  <>
                    <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
                      <MetricCard label="Total" value={validationResult.total_items} icon="📌" />
                      <MetricCard label="Passed" value={validationResult.passed} tone="good" icon="✅" />
                      <MetricCard label="Warnings" value={validationResult.warnings} tone="warn" icon="⚠️" />
                      <MetricCard label="Failed" value={validationResult.failed} tone="bad" icon="⛔" />
                    </div>

                    <div className="space-y-4">
                      {validationResult.results.slice(0, 30).map((item, index) => (
                        <CollapsibleCard
                          key={`${item.file_path}-${item.name}-${index}`}
                          title={item.name}
                          subtitle={item.file_path}
                          badge={
                            <span
                              className={`text-xs px-2 py-1 rounded-full border ${getValidationBadgeClass(item.status)}`}
                            >
                              {item.status}
                            </span>
                          }
                          defaultOpen={index === 0}
                        >
                          <div className="grid md:grid-cols-3 gap-3 text-sm mb-4">
                            <div>
                              <span className="font-semibold">Score:</span> {item.score}
                            </div>
                            <div>
                              <span className="font-semibold">Type:</span> {item.item_type}
                            </div>
                            {item.class_name && (
                              <div>
                                <span className="font-semibold">Class:</span>{" "}
                                <span className="font-mono">{item.class_name}</span>
                              </div>
                            )}
                          </div>

                          {item.issues.length > 0 ? (
                            <div className="space-y-3">
                              {item.issues.map((issue, i) => (
                                <div
                                  key={i}
                                  className="bg-gray-50 border rounded-2xl p-4 text-xs whitespace-pre-wrap"
                                >
                                  <div>
                                    <span className="font-semibold">Field:</span> {issue.field}
                                  </div>
                                  <div>
                                    <span className="font-semibold">Message:</span> {issue.message}
                                  </div>
                                  {issue.expected && (
                                    <div>
                                      <span className="font-semibold">Expected:</span> {issue.expected}
                                    </div>
                                  )}
                                  {issue.actual && (
                                    <div>
                                      <span className="font-semibold">Actual:</span> {issue.actual}
                                    </div>
                                  )}
                                </div>
                              ))}
                            </div>
                          ) : (
                            <div className="text-sm text-green-700">No issues found.</div>
                          )}
                        </CollapsibleCard>
                      ))}
                    </div>
                  </>
                ) : (
                  <div className="bg-white border rounded-3xl p-8 text-gray-500">
                    No validation results yet.
                  </div>
                )}
              </div>
            )}

            {activeTab === "evaluation" && (
              <div className="space-y-5">
                <div className="bg-white border rounded-3xl p-6 shadow-sm">
                  <h2 className="text-xl font-semibold">📊 Evaluation Metrics</h2>
                </div>

                {evaluationResult ? (
                  <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
                    <MetricCard
                      label="Total Items"
                      value={evaluationResult.metrics.total_items}
                      icon="📦"
                    />
                    <MetricCard
                      label="Avg Agreement"
                      value={evaluationResult.metrics.avg_agreement}
                      tone={evaluationResult.metrics.avg_agreement >= 0.8 ? "good" : "warn"}
                      icon="🤝"
                    />
                    <MetricCard
                      label="Pass Rate"
                      value={evaluationResult.metrics.pass_rate}
                      tone={evaluationResult.metrics.pass_rate >= 0.8 ? "good" : "warn"}
                      icon="✅"
                    />
                    <MetricCard
                      label="Warnings"
                      value={evaluationResult.metrics.warnings}
                      tone={evaluationResult.metrics.warnings === 0 ? "good" : "warn"}
                      icon="⚠️"
                    />
                    <MetricCard
                      label="Fails"
                      value={evaluationResult.metrics.fails}
                      tone={evaluationResult.metrics.fails === 0 ? "good" : "bad"}
                      icon="⛔"
                    />
                  </div>
                ) : (
                  <div className="bg-white border rounded-3xl p-8 text-gray-500">
                    No evaluation metrics yet.
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}