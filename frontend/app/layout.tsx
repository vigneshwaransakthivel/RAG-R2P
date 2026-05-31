import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "RAG-R2P Prototype",
  description: "Research-to-Project Decision Support System"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
