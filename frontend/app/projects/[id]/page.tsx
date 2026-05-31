"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Nav } from "../../../components/Nav";
import { Card } from "../../../components/Card";
import { Badge } from "../../../components/Badge";
import { api } from "../../../lib/api";
import { Paper, Project } from "../../../lib/types";

export default function ProjectPage({ params }: { params: { id: string } }) {
  const [project, setProject] = useState<Project | null>(null);
  const [papers, setPapers] = useState<Paper[]>([]);
  const [files, setFiles] = useState<FileList | null>(null);
  const [uploading, setUploading] = useState(false);
  const [openMenuId, setOpenMenuId] = useState<number | null>(null);
  const [deletingId, setDeletingId] = useState<number | null>(null);

  async function load() {
    setProject(await api.getProject(params.id));
    setPapers(await api.listPapers(params.id));
  }

  useEffect(() => {
    load();
  }, [params.id]);

  async function upload(e: React.FormEvent) {
    e.preventDefault();

    if (!files) return;

    setUploading(true);

    try {
      await api.uploadPapers(params.id, files);
      setFiles(null);
      await load();
    } catch (e: any) {
      alert(e.message || "Upload failed");
    } finally {
      setUploading(false);
    }
  }

  async function handleDeletePaper(paperId: number) {
    const ok = window.confirm("Delete this paper and its analysis?");
    if (!ok) return;

    try {
      setDeletingId(paperId);
      await api.deletePaper(params.id, paperId);
      setPapers((prev) => prev.filter((p) => p.id !== paperId));
      setOpenMenuId(null);
      await load();
    } catch (e: any) {
      alert(e.message || "Failed to delete paper");
    } finally {
      setDeletingId(null);
    }
  }

  if (!project) {
    return (
      <main className="min-h-screen bg-slate-950">
        <Nav />
        <p className="p-8 text-slate-300">Loading...</p>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-slate-950">
      <Nav />

      <section className="mx-auto max-w-6xl px-6 py-10">
        <div className="flex items-start justify-between gap-4">
          <div>
            <Badge>{project.domain || "Project"}</Badge>
            <h1 className="mt-3 text-3xl font-bold text-white">
              {project.title}
            </h1>
            <p className="mt-2 text-slate-400">{project.problem_statement}</p>
          </div>

          <Link
            href={`/projects/${params.id}/analysis`}
            className="rounded-xl bg-cyan-500 px-5 py-3 font-semibold text-slate-950 hover:bg-cyan-400"
          >
            View Analysis
          </Link>
        </div>

        <div className="mt-8 grid gap-5 md:grid-cols-3">
          <Card>
            <p className="text-sm text-slate-400">Uploaded papers</p>
            <p className="mt-2 text-3xl font-bold text-white">{papers.length}</p>
          </Card>

          <Card>
            <p className="text-sm text-slate-400">Analysed</p>
            <p className="mt-2 text-3xl font-bold text-white">
              {papers.filter((p) => p.status === "analysed").length}
            </p>
          </Card>

          <Card>
            <p className="text-sm text-slate-400">Keywords</p>
            <p className="mt-2 text-sm text-white">
              {project.keywords || "Not added"}
            </p>
          </Card>
        </div>

        <Card className="mt-8">
          <h2 className="text-xl font-semibold text-white">Upload Papers</h2>

          <form onSubmit={upload} className="mt-4 flex flex-col gap-4 md:flex-row">
            <input
              type="file"
              accept="application/pdf"
              multiple
              onChange={(e) => setFiles(e.target.files)}
              className="rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-slate-300"
            />

            <button
              disabled={uploading}
              className="rounded-xl bg-indigo-500 px-5 py-3 font-semibold text-white hover:bg-indigo-400 disabled:opacity-50"
            >
              {uploading ? "Processing..." : "Upload & Analyse"}
            </button>
          </form>
        </Card>

        <Card className="mt-8">
          <h2 className="text-xl font-semibold text-white">Papers</h2>

          {papers.length === 0 ? (
            <p className="mt-3 text-slate-400">Upload papers to start analysis.</p>
          ) : (
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="text-slate-400">
                  <tr>
                    <th className="py-3">File</th>
                    <th>Status</th>
                    <th>Pages</th>
                    <th>Uploaded</th>
                    <th className="text-right">Options</th>
                  </tr>
                </thead>

                <tbody>
                  {papers.map((p) => (
                    <tr key={p.id} className="border-t border-slate-800">
                      <td className="py-3 pr-4 text-white">{p.filename}</td>

                      <td>
                        <Badge>{p.status}</Badge>
                      </td>

                      <td className="text-slate-300">{p.page_count}</td>

                      <td className="text-slate-400">
                        {new Date(p.uploaded_at).toLocaleDateString()}
                      </td>

                      <td className="relative text-right">
                        <button
                          onClick={() =>
                            setOpenMenuId(openMenuId === p.id ? null : p.id)
                          }
                          className="rounded-lg px-3 py-1 text-xl text-slate-400 hover:bg-slate-800 hover:text-white"
                          title="Options"
                        >
                          ⋮
                        </button>

                        {openMenuId === p.id && (
                          <div className="absolute right-0 z-20 mt-2 w-36 rounded-xl border border-slate-800 bg-slate-950 p-2 shadow-xl">
                            <button
                              onClick={() => handleDeletePaper(p.id)}
                              disabled={deletingId === p.id}
                              className="w-full rounded-lg px-3 py-2 text-left text-sm text-red-400 hover:bg-red-500/10 disabled:opacity-50"
                            >
                              {deletingId === p.id ? "Deleting..." : "Delete Paper"}
                            </button>
                          </div>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      </section>
    </main>
  );
}