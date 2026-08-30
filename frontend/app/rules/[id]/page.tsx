import RuleDetailClient from "./RuleDetailClient";

export default async function RuleDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <RuleDetailClient id={id} />;
}
