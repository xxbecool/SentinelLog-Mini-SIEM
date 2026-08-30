import { Loader2, AlertCircle, Inbox } from "lucide-react";

export function LoadingBlock({ label = "Loading..." }: { label?: string }) {
  return (
    <div className="flex items-center justify-center gap-2 py-12 text-sm text-muted">
      <Loader2 size={16} className="animate-spin" />
      {label}
    </div>
  );
}

export function ErrorBlock({ message }: { message: string }) {
  return (
    <div className="flex items-center justify-center gap-2 py-12 text-sm text-sev-high">
      <AlertCircle size={16} />
      {message}
    </div>
  );
}

export function EmptyBlock({ message = "Nothing to show yet." }: { message?: string }) {
  return (
    <div className="flex flex-col items-center justify-center gap-2 py-12 text-sm text-muted">
      <Inbox size={20} />
      {message}
    </div>
  );
}
