export function Badge({ children }: { children: React.ReactNode }) {
  return <span className="rounded-full bg-indigo-500/15 px-3 py-1 text-xs font-medium text-indigo-200 ring-1 ring-indigo-400/30">{children}</span>;
}
