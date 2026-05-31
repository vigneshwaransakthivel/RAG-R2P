import Link from "next/link";

export function Nav() {
  return (
    <nav className="flex items-center justify-between border-b border-slate-800 bg-slate-950/80 px-8 py-4">
      <Link href="/" className="text-xl font-bold text-white">RAG-R2P</Link>
      <div className="flex gap-4 text-sm text-slate-300">
        <Link href="/dashboard" className="hover:text-white">Dashboard</Link>
        <Link href="/projects/new" className="hover:text-white">Create Project</Link>
      </div>
    </nav>
  );
}
