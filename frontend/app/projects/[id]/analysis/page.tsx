"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { Nav } from "../../../../components/Nav";
import { Card } from "../../../../components/Card";
import { Badge } from "../../../../components/Badge";
import { api } from "../../../../lib/api";
import { Analysis, ComparisonRow } from "../../../../lib/types";

function small(text: string, limit = 260) {
  return text ? text.slice(0, limit) + (text.length > limit ? "..." : "") : "Not found";
}

function avg(nums: number[]) {
  if (!nums.length) return 0;
  return Math.round(nums.reduce((a, b) => a + b, 0) / nums.length);
}

export default function AnalysisPage({ params }: { params: { id: string } }) {
  const [analysis, setAnalysis] = useState<Analysis[]>([]);
  const [comparison, setComparison] = useState<ComparisonRow[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function load() {
      setLoading(true);
      const analysisData = await api.getAnalysis(params.id);
      const comparisonData = await api.getComparison(params.id);
      setAnalysis(analysisData);
      setComparison(comparisonData);
      setLoading(false);
    }

    load();
  }, [params.id]);

  const noveltyScore = useMemo(() => {
    return avg(analysis.map((a) => Number(a.novelty_score || 0)).filter((n) => n > 0));
  }, [analysis]);

  const noveltyReasons = useMemo(() => {
    return analysis
      .map((a) => a.novelty_reason)
      .filter(Boolean)
      .slice(0, 3);
  }, [analysis]);

  return (
    <main className="min-h-screen bg-slate-950">
      <Nav />

      <section className="mx-auto max-w-7xl px-6 py-10">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-white">Paper Analysis</h1>
            <p className="text-slate-400">
              Ranking, useful paper insights, clean comparison, and novelty potential.
            </p>
          </div>

          <Link
            href={`/projects/${params.id}`}
            className="text-cyan-300 hover:text-cyan-200"
          >
            Back to project
          </Link>
        </div>

        {loading && <p className="mt-8 text-slate-300">Loading analysis...</p>}

        {!loading && analysis.length === 0 && (
          <Card className="mt-8">
            <p className="text-slate-300">No analysis yet. Upload papers first.</p>
          </Card>
        )}

        {!loading && analysis.length > 0 && (
          <Card className="mt-8">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <Badge>Separate Feature</Badge>
                <h2 className="mt-3 text-2xl font-semibold text-white">
                  Novelty Score
                </h2>
                <p className="mt-2 max-w-3xl text-sm leading-6 text-slate-400">
                  This score shows how much improvement/novelty opportunity exists
                  for your project based on the gaps found in the uploaded papers.
                </p>
              </div>

              <div className="rounded-2xl border border-cyan-500/30 bg-cyan-500/10 px-6 py-4 text-center">
                <p className="text-4xl font-bold text-cyan-300">{noveltyScore}%</p>
                <p className="text-xs text-slate-400">Average Novelty Potential</p>
              </div>
            </div>

            <div className="mt-5 grid gap-3">
              {noveltyReasons.length > 0 ? (
                noveltyReasons.map((reason, index) => (
                  <div
                    key={index}
                    className="rounded-xl border border-slate-800 bg-slate-950/60 p-4"
                  >
                    <p className="text-sm leading-6 text-slate-300">{reason}</p>
                  </div>
                ))
              ) : (
                <p className="text-sm text-slate-400">
                  Novelty reason is not available yet.
                </p>
              )}
            </div>
          </Card>
        )}

        <div className="mt-8 grid gap-5">
          {analysis.map((a, i) => (
            <Card key={a.paper_id}>
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <Badge>Rank #{i + 1}</Badge>
                  <h2 className="mt-3 text-xl font-semibold text-white">
                    {a.title && a.title !== "Not clearly mentioned in the paper."
                      ? a.title
                      : a.filename}
                  </h2>
                  <p className="mt-1 text-xs text-slate-500">{a.filename}</p>
                </div>

                <div className="text-right">
                  <p className="text-3xl font-bold text-cyan-300">
                    {a.relevance_score}%
                  </p>
                  <p className="text-xs text-slate-400">Relevance</p>
                </div>
              </div>

              <p className="mt-3 text-sm leading-6 text-indigo-200">
                {a.relevance_reason}
              </p>

              <div className="mt-5 grid gap-4 md:grid-cols-2">
                <Info title="Abstract" text={a.abstract} />
                <Info title="Methodology" text={a.methodology} />
                <Info title="Dataset/Database" text={a.dataset} />
                <Info title="Results" text={a.result} />
                <Info title="Limitations" text={a.limitation} />
                <Info title="Future Scope" text={a.future_scope} />
                <Info title="Gap Matrix" text={a.gap_matrix} />
                <Info title="Improvement Suggestions" text={a.improvement} />
              </div>
            </Card>
          ))}
        </div>

        {comparison.length > 0 && (
          <Card className="mt-8">
            <h2 className="text-xl font-semibold text-white">Comparison Table</h2>
            <p className="mt-2 text-sm text-slate-400">
              Clean comparison focused on paper relevance, research gaps, and
              improvement points for your project.
            </p>

            <div className="mt-4 overflow-x-auto">
              <table className="min-w-[900px] text-left text-sm">
                <thead className="text-slate-400">
                  <tr>
                    <th className="p-3">Paper Title</th>
                    <th className="p-3">Relevance %</th>
                    <th className="p-3">Gap Matrix</th>
                    <th className="p-3">Improvement</th>
                  </tr>
                </thead>

                <tbody>
                  {comparison.map((row) => (
                    <tr key={row.paper_id} className="border-t border-slate-800">
                      <td className="p-3 font-medium text-white">
                        {row.paper_name}
                      </td>
                      <td className="p-3 text-cyan-300">
                        {row.relevance_score}%
                      </td>
                      <td className="p-3 text-slate-300">
                        {small(row.gap_matrix, 320)}
                      </td>
                      <td className="p-3 text-slate-300">
                        {small(row.improvement, 320)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        )}
      </section>
    </main>
  );
}

function Info({ title, text }: { title: string; text: string }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-950/60 p-4">
      <h3 className="font-semibold text-white">{title}</h3>
      <p className="mt-2 text-sm leading-6 text-slate-400">{small(text)}</p>
    </div>
  );
}