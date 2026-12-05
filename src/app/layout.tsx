import type { Metadata } from "next";
import type { ReactNode } from "react";
import "./globals.css";

export const metadata: Metadata = {
  title: "IELIX — AI IELTS preparation in Telegram",
  description:
    "IELIX: Telegram bot, Mini App and FastAPI backend for IELTS Writing, Speaking, Reading and Listening with Gemini AI and Telegram Stars subscriptions.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className="bg-[#0a0b1e] text-slate-100 antialiased">{children}</body>
    </html>
  );
}
