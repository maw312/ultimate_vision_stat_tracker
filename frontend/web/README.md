# AutoStat Frontend

This folder is a placeholder for a React/Next.js interface that will:
- Upload videos for processing
- Review low-confidence events with overlayed bounding boxes
- Present dashboards for player and team statistics

Suggested bootstrap:
1. `npx create-next-app@latest .`
2. Add pages for upload/review/stats and wire them to the FastAPI endpoints in `backend/api`.
3. Use a video player library (e.g., `react-player`) and canvas/SVG overlays for bounding boxes.

Styling and component choices are open; prefer a pragmatic design system (Chakra, MUI, or Tailwind).
