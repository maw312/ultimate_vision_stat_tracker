"use client";

import { saveAssignments } from "@/lib/api";
import { useCallback, useState } from "react";

interface PlayerAssignerProps {
  jobId: string;
  trackIds: number[];                        // all unique track IDs seen in events
  initial: Record<string, string>;           // existing assignments { "3": "Alice" }
  onSaved: (assignments: Record<string, string>) => void;
}

export default function PlayerAssigner({ jobId, trackIds, initial, onSaved }: PlayerAssignerProps) {
  const [names, setNames] = useState<Record<string, string>>(initial);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  const handleChange = useCallback((trackId: string, value: string) => {
    setNames((prev) => ({ ...prev, [trackId]: value }));
    setSaved(false);
  }, []);

  const handleSave = async () => {
    setSaving(true);
    try {
      const result = await saveAssignments(jobId, names);
      onSaved(result);
      setSaved(true);
    } finally {
      setSaving(false);
    }
  };

  if (trackIds.length === 0) return null;

  return (
    <div className="bg-white border border-gray-200 rounded-xl overflow-hidden">
      <div className="px-5 py-4 border-b border-gray-100 flex items-center justify-between">
        <div>
          <h3 className="font-semibold text-gray-900">Assign Players to Tracks</h3>
          <p className="text-xs text-gray-500 mt-0.5">
            Give each track a name. Tracks with the same name are merged in the stats.
          </p>
        </div>
        <button
          onClick={handleSave}
          disabled={saving}
          className="px-4 py-2 bg-indigo-600 hover:bg-indigo-700 disabled:opacity-40 text-white text-sm font-medium rounded-lg transition-colors"
        >
          {saving ? "Saving…" : saved ? "Saved ✓" : "Save & update stats"}
        </button>
      </div>

      <div className="divide-y divide-gray-100">
        {trackIds.map((trackId) => (
          <div key={trackId} className="flex items-center gap-4 px-5 py-3">
            <span className="text-sm text-gray-500 font-mono w-20 shrink-0">
              Track {trackId}
            </span>
            <input
              type="text"
              placeholder="e.g. Alice"
              value={names[String(trackId)] ?? ""}
              onChange={(e) => handleChange(String(trackId), e.target.value)}
              className="flex-1 border border-gray-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-300"
            />
          </div>
        ))}
      </div>
    </div>
  );
}
