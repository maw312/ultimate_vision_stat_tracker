"use client";

import ProgressBar from "@/components/ProgressBar";
import StatusBadge from "@/components/StatusBadge";
import { getJobStatus } from "@/lib/api";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

interface Props {
  params: { jobId: string };
}

export default function JobPage({ params }: Props) {
  const { jobId } = params;
  const router = useRouter();
  const [job, setJob] = useState<Awaited<ReturnType<typeof getJobStatus>> | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    const poll = async () => {
      try {
        const data = await getJobStatus(jobId);
        if (!active) return;
        setJob(data);
        if (data.status === "completed") {
          router.push(`/stats/${jobId}`);
        } else if (data.status === "failed") {
          setError(data.error ?? "Pipeline failed.");
        }
      } catch (err) {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to fetch job status");
      }
    };

    poll();
    const id = setInterval(poll, 2000);
    return () => { active = false; clearInterval(id); };
  }, [jobId, router]);

  if (error) {
    return (
      <div className="max-w-lg mx-auto">
        <h1 className="text-2xl font-bold mb-4">Processing Failed</h1>
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-sm text-red-700 font-mono whitespace-pre-wrap">
          {error}
        </div>
        <a href="/upload" className="mt-6 inline-block text-indigo-600 hover:underline text-sm">
          ← Upload another video
        </a>
      </div>
    );
  }

  if (!job) {
    return (
      <div className="max-w-lg mx-auto">
        <p className="text-gray-500 animate-pulse">Loading…</p>
      </div>
    );
  }

  const stageLabel: Record<string, string> = {
    queued: "Waiting to start…",
    processing:
      job.progress < 10 ? "Starting pipeline…" :
      job.progress < 40 ? "Extracting frames…" :
      job.progress < 60 ? "Running YOLO detection…" :
      job.progress < 75 ? "Tracking players…" :
      job.progress < 90 ? "Inferring events…" :
      "Saving results…",
    completed: "Done!",
    failed: "Failed",
  };

  return (
    <div className="max-w-lg mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold mb-1">Processing Video</h1>
        <p className="text-gray-500 text-sm truncate">{job.filename}</p>
      </div>

      <div className="bg-white border border-gray-200 rounded-xl p-6 space-y-4">
        <div className="flex items-center justify-between">
          <StatusBadge status={job.status} />
          <span className="text-sm text-gray-500 font-mono">{job.progress}%</span>
        </div>
        <ProgressBar progress={job.progress} />
        <p className="text-sm text-gray-600">{stageLabel[job.status]}</p>
      </div>

      <p className="text-xs text-gray-400">
        This page updates automatically. You&apos;ll be redirected when processing completes.
      </p>
    </div>
  );
}
