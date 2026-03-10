import type { Metadata } from "next";
import "./globals.css";
import { Providers } from "./providers";

export const metadata: Metadata = {
  title: "Polymarket Terminal",
  description: "Professional Bloomberg-style terminal for prediction markets",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-terminal-bg antialiased">
        <Providers>
          {children}
        </Providers>
      </body>
    </html>
  );
}
