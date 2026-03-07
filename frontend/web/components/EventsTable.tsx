import type { EventRecord } from "@/lib/api";

interface EventsTableProps {
  events: EventRecord[];
}

function confidenceColour(c: number): string {
  if (c < 0.4) return "text-red-600";
  if (c < 0.6) return "text-yellow-600";
  return "text-green-600";
}

export default function EventsTable({ events }: EventsTableProps) {
  if (events.length === 0) {
    return <p className="text-gray-500 text-sm">No events recorded.</p>;
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-gray-200">
      <table className="min-w-full text-sm divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            {["Frame", "Type", "Track ID", "Confidence", "Review"].map((h) => (
              <th
                key={h}
                className="px-4 py-3 text-left font-medium text-gray-500 uppercase tracking-wider text-xs"
              >
                {h}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-100">
          {events.map((e) => (
            <tr key={e.id} className={e.needs_review && !e.reviewed ? "bg-yellow-50" : ""}>
              <td className="px-4 py-2 font-mono">{e.frame_idx}</td>
              <td className="px-4 py-2 capitalize">{e.event_type}</td>
              <td className="px-4 py-2 font-mono">{e.track_id}</td>
              <td className={`px-4 py-2 font-mono ${confidenceColour(e.confidence)}`}>
                {(e.confidence * 100).toFixed(0)}%
              </td>
              <td className="px-4 py-2">
                {e.reviewed ? (
                  <span className="text-green-600">Reviewed</span>
                ) : e.needs_review ? (
                  <span className="text-yellow-600 font-medium">Flagged</span>
                ) : (
                  <span className="text-gray-400">—</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
