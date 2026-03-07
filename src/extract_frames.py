from __future__ import annotations

import argparse
from pathlib import Path
from typing import Optional

import cv2


def extract_frames(video_path: Path, output_dir: Path, stride: int = 1, limit: Optional[int] = None) -> int:
    """
    Extract frames from a video file at a fixed stride.
    Returns the number of frames written.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise ValueError(f"Could not open video: {video_path}")

    frame_idx = 0
    saved = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % stride == 0:
            frame_path = output_dir / f"frame_{frame_idx:06d}.jpg"
            cv2.imwrite(str(frame_path), frame)
            saved += 1
            if limit is not None and saved >= limit:
                break

        frame_idx += 1

    cap.release()
    return saved


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract frames from a video file.")
    parser.add_argument("video", type=Path, help="Path to the source video.")
    parser.add_argument("output_dir", type=Path, help="Directory where frames will be stored.")
    parser.add_argument("--stride", type=int, default=1, help="Keep one frame every N frames.")
    parser.add_argument("--limit", type=int, default=None, help="Optional cap on number of frames.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    written = extract_frames(args.video, args.output_dir, stride=args.stride, limit=args.limit)
    print(f"Wrote {written} frames to {args.output_dir}")


if __name__ == "__main__":
    main()
