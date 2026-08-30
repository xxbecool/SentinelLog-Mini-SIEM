import { Suspense } from "react";
import SearchClient from "./SearchClient";
import { LoadingBlock } from "@/components/DataState";

export default function SearchPage() {
  return (
    <Suspense fallback={<LoadingBlock />}>
      <SearchClient />
    </Suspense>
  );
}
