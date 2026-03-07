import EventsTable from "@/components/EventsTable";
import StatsClient from "./StatsClient";
import { getAssignments, getEvents, getStats } from "@/lib/api";
import Link from "next/link";

interface Props {
  params: { jobId: string };
}

export default async function StatsPage({ params }: Props) {
  const { jobId } = params;

  const [summary, events, assignments] = await Promise.all([
    getStats(jobId),
    getEvents(jobId),
    getAssignments(jobId),
  ]);

  const flaggedCount = events.filter((e) => e.needs_review && !e.reviewed).length;
  const touches = Object.entries(summary.player_touches).sort((a, b) => b[1] - a[1]);
  const trackIds = [...new Set(events.map((e) => e.track_id))].sort((a, b) => a - b);
  const total = Object.values(summary.player_touches).reduce((s, n) => s + n, 0);

  return (
    <div className="space-y-10">
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold">Match Stats</h1>
          <p className="text-gray-500 text-sm mt-1">Job: {jobId}</p>
        </div>
        <Link href="/upload" className="text-sm text-indigo-600 hover:underline">
          ← New video
        </Link>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-3 gap-4">
        <div className="bg-white border border-gray-200 rounded-xl p-5">
          <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">Frames tracked</p>
          <p className="text-3xl font-bold">{summary.frames_tracked.toLocaleString()}</p>
        </div>
        <div className="bg-white border border-gray-200 rounded-xl p-5">
          <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">Total events</p>
          <p className="text-3xl font-bold">{events.length}</p>
        </div>
        <div className={`border rounded-xl p-5 ${flaggedCount > 0 ? "bg-yellow-50 border-yellow-200" : "bg-white border-gray-200"}`}>
          <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">Needs review</p>
          <p className="text-3xl font-bold">{flaggedCount}</p>
        </div>
      </div>

      {/* Review CTA */}
      {flaggedCount > 0 && (
        <div className="flex items-center justify-between bg-yellow-50 border border-yellow-200 rounded-xl px-6 py-4">
          <div>
            <p className="font-medium text-yellow-800">
              {flaggedCount} event{flaggedCount !== 1 ? "s" : ""} flagged for review
            </p>
            <p className="text-sm text-yellow-700 mt-0.5">
              Low-confidence detections need your confirmation to improve accuracy.
            </p>
          </div>
          <Link
            href={`/review/${jobId}`}
            className="ml-4 shrink-0 px-4 py-2 bg-yellow-500 hover:bg-yellow-600 text-white text-sm font-medium rounded-lg transition-colors"
          >
            Review now
          </Link>
        </div>
      )}

      {/* Player touches */}
      <div>
        <h2 className="text-lg font-semibold mb-3">Player Touches</h2>
        {touches.length === 0 ? (
          <p className="text-gray-500 text-sm">No touches recorded.</p>
        ) : (
          <div className="bg-white border border-gray-200 rounded-xl overflow-hidden">
            <table className="min-w-full text-sm divide-y divide-gray-100">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Player</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Touches</th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">Share</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-100">
                {touches.map(([label, count]) => {
                  const pct = total > 0 ? Math.round((count / total) * 100) : 0;
                  return (
                    <tr key={label}>
                      <td className="px-4 py-2 font-medium">{label}</td>
                      <td className="px-4 py-2 font-bold">{count}</td>
                      <td className="px-4 py-2">
                        <div className="flex items-center gap-2">
                          <div className="flex-1 bg-gray-100 rounded-full h-2 max-w-32">
                            <div className="h-2 bg-indigo-500 rounded-full" style={{ width: `${pct}%` }} />
                          </div>
                          <span className="text-gray-500 text-xs">{pct}%</span>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Player assignment (client component for interactivity) */}
      <div>
        <h2 className="text-lg font-semibold mb-3">Assign Players to Tracks</h2>
        <StatsClient jobId={jobId} trackIds={trackIds} initialAssignments={assignments} />
      </div>

      {/* All events */}
      <div>
        <h2 className="text-lg font-semibold mb-3">All Events</h2>
        <EventsTable events={events} />
      </div>
    </div>
  );
}
