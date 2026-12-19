import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Imagined Cosmos — Continuing where Einstein left us",
  description:
    "Explore the observations, models, and testable hypotheses behind dark energy and the cosmological constant.",
  metadataBase: new URL("https://imagined-cosmos.example.com"),
  openGraph: {
    type: "website",
    siteName: "Imagined Cosmos",
    title: "Imagined Cosmos — Continuing where Einstein left us",
    description:
      "Explore the observations, models, and testable hypotheses behind dark energy and the cosmological constant.",
    url: "https://imagined-cosmos.example.com",
  },
  twitter: {
    card: "summary_large_image",
    title: "Imagined Cosmos — Continuing where Einstein left us",
    description:
      "Explore the observations, models, and testable hypotheses behind dark energy and the cosmological constant.",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
