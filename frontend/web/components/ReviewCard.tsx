"use client";

import type { Correction, EventRecord } from "@/lib/api";
import { frameUrl } from "@/lib/api";
import { useState } from "react";

const EVENT_TYPES = ["touch", "possession_change", "turnover", "false_positive"];

interface ReviewCardProps {
  event: EventRecord;
  jobId: string;
  total: number;
  current: number;
  onAction: (eventId: number, correction: Correction) => Promise<void>;
}

function ConfidenceBadge({ value }: { value: number }) {
  const colour =
    value < 0.4 ? "bg-red-100 text-red-700" :
    value < 0.6 ? "bg-yellow-100 text-yellow-700" :
    "bg-green-100 text-green-700";
  return (
    <span className={`inline-block px-2 py-0.5 rounded text-xs font-mono font-medium ${colour}`}>
      {(value * 100).toFixed(0)}% confidence
    </span>
  );
}

export default function ReviewCard({ event, jobId, total, current, onAction }: ReviewCardProps) {
  const [correcting, setCorrecting] = useState(false);
  const [correctedType, setCorrectedType] = useState(event.event_type);
  const [notes, setNotes] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const submit = async (action: Correction["action"], type?: string) => {
    setSubmitting(true);
    await onAction(event.id, {
      action,
      corrected_event_type: type,
      notes: notes || undefined,
    });
    setSubmitting(false);
  };

  const imgSrc = frameUrl(jobId, event.frame_idx, event.metadata?.bbox);

  return (
    <div className="bg-white border border-gray-200 rounded-xl overflow-hidden shadow-sm">
      {/* Header */}
      <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="text-sm text-gray-500">
            {current} of {total}
          </span>
          <ConfidenceBadge value={event.confidence} />
        </div>
        <div className="text-sm text-gray-500">
          Frame <span className="font-mono">{event.frame_idx}</span> · Track{" "}
          <span className="font-mono">{event.track_id}</span>
        </div>
      </div>

      {/* Frame image */}
      <div className="bg-black flex items-center justify-center min-h-48">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img
          src={imgSrc}
          alt={`Frame ${event.frame_idx}`}
          className="max-h-72 object-contain"
          onError={(e) => {
            (e.target as HTMLImageElement).style.display = "none";
          }}
        />
      </div>

      {/* Event info + actions */}
      <div className="px-6 py-5 space-y-4">
        <div>
          <p className="text-xs text-gray-500 uppercase tracking-wider mb-1">Detected event</p>
          <p className="font-semibold capitalize">{event.event_type}</p>
        </div>

        {!correcting ? (
          <div className="flex gap-3">
            <button
              onClick={() => submit("confirm")}
              disabled={submitting}
              className="flex-1 py-2 bg-green-600 hover:bg-green-700 text-white text-sm font-medium rounded-lg disabled:opacity-40 transition-colors"
            >
              Confirm
            </button>
            <button
              onClick={() => setCorrecting(true)}
              disabled={submitting}
              className="flex-1 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium rounded-lg disabled:opacity-40 transition-colors"
            >
              Correct
            </button>
            <button
              onClick={() => submit("dismiss")}
              disabled={submitting}
              className="flex-1 py-2 bg-gray-100 hover:bg-gray-200 text-gray-700 text-sm font-medium rounded-lg disabled:opacity-40 transition-colors"
            >
              Dismiss
            </button>
          </div>
        ) : (
          <div className="space-y-3">
            <div>
              <label className="block text-xs text-gray-500 mb-1">Correct event type</label>
              <select
                value={correctedType}
                onChange={(e) => setCorrectedType(e.target.value)}
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm"
              >
                {EVENT_TYPES.map((t) => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs text-gray-500 mb-1">Notes (optional)</label>
              <input
                type="text"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="e.g. player dropped it"
                className="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm"
              />
            </div>
            <div className="flex gap-3">
              <button
                onClick={() => submit("correct", correctedType)}
                disabled={submitting}
                className="flex-1 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-medium rounded-lg disabled:opacity-40 transition-colors"
              >
                Save correction
              </button>
              <button
                onClick={() => setCorrecting(false)}
                disabled={submitting}
                className="px-4 py-2 text-gray-600 text-sm hover:text-gray-900"
              >
                Cancel
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
