import UserDetailClient from "./UserDetailClient";

export default async function UserDetailPage({ params }: { params: Promise<{ username: string }> }) {
  const { username } = await params;
  return <UserDetailClient username={username} />;
}
