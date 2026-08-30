"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  ListOrdered,
  AlertTriangle,
  ShieldAlert,
  ListChecks,
  Globe,
  User,
  Server,
  Workflow,
  Info,
} from "lucide-react";

const NAV_SECTIONS: { title: string; items: { href: string; label: string; icon: typeof LayoutDashboard }[] }[] = [
  {
    title: "",
    items: [{ href: "/", label: "Overview", icon: LayoutDashboard }],
  },
  {
    title: "Investigate",
    items: [
      { href: "/events", label: "Events", icon: ListOrdered },
      { href: "/alerts", label: "Alerts", icon: AlertTriangle },
      { href: "/incidents", label: "Incidents", icon: ShieldAlert },
    ],
  },
  {
    title: "Detection",
    items: [{ href: "/rules", label: "Detection Rules", icon: ListChecks }],
  },
  {
    title: "Analysis",
    items: [
      { href: "/ip-analysis", label: "IP Analysis", icon: Globe },
      { href: "/user-analysis", label: "User Analysis", icon: User },
    ],
  },
  {
    title: "",
    items: [
      { href: "/log-sources", label: "Log Sources", icon: Server },
      { href: "/architecture", label: "Architecture", icon: Workflow },
      { href: "/about", label: "About", icon: Info },
    ],
  },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="hidden w-56 shrink-0 border-r border-border bg-surface md:flex md:flex-col">
      <div className="px-4 py-4">
        <Link href="/" className="block">
          <div className="text-sm font-bold tracking-wider text-foreground">SENTINELLOG</div>
          <div className="text-[11px] text-muted">Mini SIEM</div>
        </Link>
      </div>
      <nav className="flex-1 space-y-4 overflow-y-auto px-2 pb-4">
        {NAV_SECTIONS.map((section, idx) => (
          <div key={idx}>
            {section.title && (
              <div className="px-2 pb-1 text-[10px] font-semibold tracking-widest text-muted uppercase">
                {section.title}
              </div>
            )}
            <div className="space-y-0.5">
              {section.items.map((item) => {
                const active = pathname === item.href;
                const Icon = item.icon;
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    className={`flex items-center gap-2 rounded px-2 py-1.5 text-sm transition-colors ${
                      active
                        ? "bg-accent/15 text-accent"
                        : "text-foreground/80 hover:bg-surface-2 hover:text-foreground"
                    }`}
                  >
                    <Icon size={16} strokeWidth={1.75} />
                    {item.label}
                  </Link>
                );
              })}
            </div>
          </div>
        ))}
      </nav>
    </aside>
  );
}
