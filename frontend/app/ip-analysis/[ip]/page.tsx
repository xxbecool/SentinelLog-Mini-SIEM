import IPDetailClient from "./IPDetailClient";

export default async function IPDetailPage({ params }: { params: Promise<{ ip: string }> }) {
  const { ip } = await params;
  return <IPDetailClient ip={ip} />;
}
