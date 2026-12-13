import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "AutoML Studio | Compare ML Models",
  description: "Upload a dataset and automatically compare machine-learning models without writing code.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
