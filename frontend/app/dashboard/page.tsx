"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Nav } from "../../components/Nav";
import { Card } from "../../components/Card";
import { api } from "../../lib/api";
import { Project } from "../../lib/types";

export default function DashboardPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [openMenuId, setOpenMenuId] = useState<number | null>(null);
  const [deletingId, setDeletingId] = useState<number | null>(null);

  async function load() {
    try {
      setLoading(true);
      setError("");
      setProjects(await api.listProjects());
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleDeleteProject(projectId: number) {
    const ok = window.confirm("Delete this project and all uploaded papers?");
    if (!ok) return;

    try {
      setDeletingId(projectId);
      await api.deleteProject(projectId);
      setProjects((prev) => prev.filter((p) => p.id !== projectId));
      setOpenMenuId(null);
    } catch (e: any) {
      alert(e.message || "Failed to delete project");
    } finally {
      setDeletingId(null);
    }
  }

  useEffect(() => {
    load();
  }, []);

  return (
    <main className="min-h-screen bg-slate-950">
      <Nav />

      <section className="mx-auto max-w-6xl px-6 py-10">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-white">Projects</h1>
            <p className="text-slate-400">Saved research analysis workspaces.</p>
          </div>

          <Link
            href="/projects/new"
            className="rounded-xl bg-indigo-500 px-5 py-3 font-semibold text-white hover:bg-indigo-400"
          >
            Create Project
          </Link>
        </div>

        {loading && <p className="mt-10 text-slate-300">Loading projects...</p>}

        {error && <p className="mt-10 text-red-300">{error}</p>}

        {!loading && projects.length === 0 && (
          <Card className="mt-10">
            <h2 className="text-xl font-semibold text-white">
              Create your first project
            </h2>
            <p className="mt-2 text-slate-400">No projects are saved yet.</p>
          </Card>
        )}

        <div className="mt-8 grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {projects.map((p) => (
            <Card key={p.id} className="relative transition hover:border-indigo-400">
              <div className="absolute right-3 top-3 z-20">
                <button
                  onClick={(e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    setOpenMenuId(openMenuId === p.id ? null : p.id);
                  }}
                  className="rounded-lg px-3 py-1 text-xl text-slate-400 hover:bg-slate-800 hover:text-white"
                  title="Options"
                >
                  ⋮
                </button>

                {openMenuId === p.id && (
                  <div className="absolute right-0 mt-2 w-40 rounded-xl border border-slate-800 bg-slate-950 p-2 shadow-xl">
                    <button
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        handleDeleteProject(p.id);
                      }}
                      disabled={deletingId === p.id}
                      className="w-full rounded-lg px-3 py-2 text-left text-sm text-red-400 hover:bg-red-500/10 disabled:opacity-50"
                    >
                      {deletingId === p.id ? "Deleting..." : "Delete Project"}
                    </button>
                  </div>
                )}
              </div>

              <Link href={`/projects/${p.id}`} className="block pr-8">
                <h2 className="text-xl font-semibold text-white">{p.title}</h2>
                <p className="mt-2 text-sm text-cyan-300">{p.domain}</p>
                <p className="mt-3 line-clamp-3 text-sm text-slate-400">
                  {p.problem_statement}
                </p>
                <p className="mt-4 text-sm text-slate-300">
                  Papers: {p.paper_count}
                </p>
              </Link>
            </Card>
          ))}
        </div>
      </section>
    </main>
  );
}