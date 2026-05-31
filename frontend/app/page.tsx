import Link from "next/link";
import { Nav } from "../components/Nav";
import { Card } from "../components/Card";

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-950">
      <Nav />
      <section className="mx-auto max-w-6xl px-6 py-20">
        <div className="max-w-3xl">
          <p className="mb-4 text-sm font-semibold text-cyan-300">Research-to-Project Decision Support</p>
          <h1 className="text-5xl font-bold leading-tight text-white">Turn uploaded research papers into project decisions.</h1>
          <p className="mt-6 text-lg text-slate-300">Create a project idea, upload papers, extract paper text, compare papers, and calculate relevance percentage to your idea.</p>
          <Link href="/dashboard" className="mt-8 inline-flex rounded-xl bg-indigo-500 px-6 py-3 font-semibold text-white hover:bg-indigo-400">Open Dashboard</Link>
        </div>
        <div className="mt-12 grid gap-5 md:grid-cols-3">
          {["PDF text extraction", "Paper comparison", "Relevance ranking"].map(item => <Card key={item}><h3 className="font-semibold text-white">{item}</h3><p className="mt-2 text-sm text-slate-400">Built from your uploaded PDFs and stored per project.</p></Card>)}
        </div>
      </section>
    </main>
  );
}
