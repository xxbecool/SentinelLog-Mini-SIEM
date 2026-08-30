# Frontend

The SentinelLog dashboard: Next.js (App Router) + TypeScript + Tailwind CSS +
Recharts + Lucide icons. A dark, dense SOC-style console -- see the root
README's Screenshots section.

```text
frontend/
├── app/                  # routes (App Router): overview, events, alerts,
│                         # incidents, rules, ip-analysis, user-analysis,
│                         # log-sources, architecture, about, search
├── components/           # shared UI: badges, panels, tables, the
│                         # scenario launcher, filter controls
├── lib/                  # API client (lib/api.ts), a small useFetch hook,
│                         # date/number formatting helpers
└── types/                # TypeScript types mirroring the backend's
                          # Pydantic schemas
```

## Local development

```bash
cp .env.example .env.local   # NEXT_PUBLIC_API_URL -- defaults to localhost:8000
npm install
npm run dev                  # http://localhost:3000
```

Requires the backend running (see the root README) -- every page fetches
directly from `NEXT_PUBLIC_API_URL`; there's no server-side data layer here.

## Notes

- Next.js 16 requires `params`/`searchParams` to be read asynchronously in
  Server Components. Every dynamic route here follows the same pattern: a
  thin `page.tsx` server wrapper awaits `params` and hands the resolved value
  to a `*Client.tsx` client component that does the actual data fetching and
  rendering.
- Deployed to Vercel with the project's Root Directory set to `frontend` --
  see the root README's Installation section.
