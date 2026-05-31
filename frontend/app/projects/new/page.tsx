"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";
import { Nav } from "../../../components/Nav";
import { Card } from "../../../components/Card";
import { api } from "../../../lib/api";

export default function NewProjectPage() {
  const router = useRouter();
  const [form, setForm] = useState({ title: "", domain: "", problem_statement: "", objective: "", keywords: "" });
  const [saving, setSaving] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setSaving(true);
    const project = await api.createProject(form);
    router.push(`/projects/${project.id}`);
  }

  const inputClass = "w-full rounded-xl border border-slate-700 bg-slate-950 px-4 py-3 text-white outline-none focus:border-indigo-400";
  return <main className="min-h-screen bg-slate-950"><Nav />
    <section className="mx-auto max-w-3xl px-6 py-10">
      <h1 className="text-3xl font-bold text-white">Create Project</h1>
      <Card className="mt-6">
        <form onSubmit={submit} className="space-y-4">
          <input className={inputClass} placeholder="Project title" required value={form.title} onChange={e => setForm({...form, title: e.target.value})} />
          <input className={inputClass} placeholder="Domain" value={form.domain} onChange={e => setForm({...form, domain: e.target.value})} />
          <textarea className={inputClass} placeholder="Problem statement" rows={4} value={form.problem_statement} onChange={e => setForm({...form, problem_statement: e.target.value})} />
          <textarea className={inputClass} placeholder="Objective" rows={3} value={form.objective} onChange={e => setForm({...form, objective: e.target.value})} />
          <input className={inputClass} placeholder="Keywords comma separated" value={form.keywords} onChange={e => setForm({...form, keywords: e.target.value})} />
          <button disabled={saving} className="rounded-xl bg-indigo-500 px-5 py-3 font-semibold text-white hover:bg-indigo-400 disabled:opacity-50">{saving ? "Creating..." : "Create Project"}</button>
        </form>
      </Card>
    </section>
  </main>;
}
