import "@fontsource-variable/inter";
import "./globals.css";
export const metadata = {
  title: "FlowCount AI · People Detection & Counting",
  icons: { icon: "/logo.svg" },
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
