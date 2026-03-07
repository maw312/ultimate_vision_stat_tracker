const colours: Record<string, string> = {
  queued: "bg-gray-100 text-gray-600",
  processing: "bg-blue-100 text-blue-700",
  completed: "bg-green-100 text-green-700",
  failed: "bg-red-100 text-red-700",
};

interface StatusBadgeProps {
  status: string;
}

export default function StatusBadge({ status }: StatusBadgeProps) {
  return (
    <span
      className={`inline-block px-3 py-1 rounded-full text-sm font-medium capitalize ${colours[status] ?? "bg-gray-100 text-gray-600"}`}
    >
      {status}
    </span>
  );
}
