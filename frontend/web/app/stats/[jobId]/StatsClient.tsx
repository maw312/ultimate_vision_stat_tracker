"use client";

import PlayerAssigner from "@/components/PlayerAssigner";
import { useRouter } from "next/navigation";

interface Props {
  jobId: string;
  trackIds: number[];
  initialAssignments: Record<string, string>;
}

export default function StatsClient({ jobId, trackIds, initialAssignments }: Props) {
  const router = useRouter();

  const handleSaved = () => {
    // Refresh the server component so the touches table reflects new player names
    router.refresh();
  };

  return (
    <PlayerAssigner
      jobId={jobId}
      trackIds={trackIds}
      initial={initialAssignments}
      onSaved={handleSaved}
    />
  );
}
