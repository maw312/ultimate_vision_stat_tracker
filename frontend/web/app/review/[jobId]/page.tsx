"use client";

import ReviewCard from "@/components/ReviewCard";
import type { Correction, EventRecord } from "@/lib/api";
import { getEvents, recomputeStats, submitCorrection } from "@/lib/api";
import Link from "next/link";
import { useEffect, useState } from "react";

interface Props {
  params: { jobId: string };
}

type Phase = "loading" | "reviewing" | "done" | "error";

export default function ReviewPage({ params }: Props) {
  const { jobId } = params;
  const [events, setEvents] = useState<EventRecord[]>([]);
  const [index, setIndex] = useState(0);
  const [phase, setPhase] = useState<Phase>("loading");
  const [reviewed, setReviewed] = useState(0);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getEvents(jobId, true)
      .then((data) => {
        setEvents(data);
        setPhase(data.length === 0 ? "done" : "reviewing");
      })
      .catch((err) => {
        setError(err instanceof Error ? err.message : "Failed to load events");
        setPhase("error");
      });
  }, [jobId]);

  const handleAction = async (eventId: number, correction: Correction) => {
    await submitCorrection(eventId, correction);
    const next = index + 1;
    setReviewed((r) => r + 1);
    if (next >= events.length) {
      // Trigger stats recompute then show done screen
      await recomputeStats(jobId).catch(() => {});
      setPhase("done");
    } else {
      setIndex(next);
    }
  };

  if (phase === "loading") {
    return <p className="text-gray-500 animate-pulse">Loading flagged events…</p>;
  }

  if (phase === "error") {
    return (
      <div>
        <p className="text-red-600">{error}</p>
        <Link href={`/stats/${jobId}`} className="text-indigo-600 text-sm hover:underline mt-4 inline-block">
          ← Back to stats
        </Link>
      </div>
    );
  }

  if (phase === "done") {
    return (
      <div className="max-w-lg mx-auto text-center space-y-6">
        <div className="text-5xl">✓</div>
        <h1 className="text-2xl font-bold">Review complete</h1>
        <p className="text-gray-500">
          {reviewed === 0
            ? "No flagged events to review."
            : `You reviewed ${reviewed} event${reviewed !== 1 ? "s" : ""}. Stats have been updated.`}
        </p>
        <Link
          href={`/stats/${jobId}`}
          className="inline-block px-6 py-3 bg-indigo-600 text-white font-medium rounded-lg hover:bg-indigo-700 transition-colors"
        >
          View updated stats
        </Link>
      </div>
    );
  }

  const current = events[index];

  return (
    <div className="max-w-xl mx-auto space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Review Events</h1>
        <Link href={`/stats/${jobId}`} className="text-sm text-gray-500 hover:text-gray-900">
          Skip all →
        </Link>
      </div>

      <p className="text-sm text-gray-500">
        These events were flagged because the model had low confidence. Confirm, correct, or dismiss each one.
      </p>

      <ReviewCard
        key={current.id}
        event={current}
        jobId={jobId}
        total={events.length}
        current={index + 1}
        onAction={handleAction}
      />
    </div>
  );
}
