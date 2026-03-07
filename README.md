# AutoStat
Human-in-the-Loop Computer Vision Analytics for Ultimate Frisbee

AutoStat is a web-based analytics platform that converts raw Ultimate Frisbee match footage into structured player and team statistics using computer vision, with built-in human-in-the-loop correction for ambiguous or low-confidence events.

The project focuses on end-to-end applied data science: transforming unstructured video into reliable, interpretable analytics through machine learning, rule-based inference, and user feedback.

---

## Features

### Video-to-Stats Pipeline
- Upload match or point-level video footage
- Automatically detect players and the frisbee using deep learning
- Track players across frames with consistent IDs
- Extract spatiotemporal trajectories from video

### Automated Analytics
- Player-level statistics:
  - Touches
  - Completions and completion percentage
  - Distance covered
  - Time on field
- Team-level statistics:
  - Possessions
  - Turnovers
  - Average possession length
- Movement visualizations and heatmaps

### Human-in-the-Loop Review
- Confidence-based flagging of uncertain detections and events
- Interactive video review interface
- Manual correction of:
  - Player identities
  - Catch and turnover events
  - Possession changes
- Corrections are stored and used to improve data quality

### Export and Reporting
- Export cleaned statistics to CSV
- Visual summaries suitable for post-game analysis

---

## System Architecture

Frontend (Web UI)
- Video upload and review
- Event correction interface
- Analytics dashboards

Backend API (FastAPI)
- Asynchronous video processing jobs
- Computer vision inference orchestration
- Statistics aggregation logic

Computer Vision Pipeline
- Object detection using YOLOv8
- Multi-object tracking using ByteTrack
- Event inference and confidence scoring
- Trajectory extraction

Database
- Raw detections and tracks
- Events and confidence scores
- Human corrections
- Final statistics

---

## Technical Stack

### Computer Vision and Machine Learning
- Python
- OpenCV for video processing
- YOLOv8 (Ultralytics) for object detection
- ByteTrack for multi-object tracking

### Backend
- FastAPI for REST APIs
- Asynchronous job queue (Celery or RQ)
- PostgreSQL for structured analytics data

### Frontend
- React or Next.js
- Video player with overlayed bounding boxes
- Interactive correction tools

### Data and Visualization
- NumPy and Pandas
- Matplotlib or Plotly for analytics visualizations

---

## Repository Structure

.
├── data/
│   ├── raw_videos/
│   ├── frames/
│   └── annotations/
├── src/
│   ├── extract_frames.py
│   ├── detect.py
│   ├── track.py
│   ├── events.py
│   ├── stats.py
│   └── visualize.py
├── backend/
│   └── api/
├── frontend/
│   └── web/
├── notebooks/
│   └── exploration.ipynb
├── requirements.txt
└── README.md

---

## Current Status

- Video ingestion and frame extraction implemented
- Player detection using pre-trained YOLO models
- Multi-object tracking with persistent IDs
- Trajectory extraction and visualization

In progress:
- Frisbee-specific model fine-tuning
- Event inference (passes and possessions)
- Human-in-the-loop correction interface
- Full statistics aggregation pipeline

---

## Project Goals

This project is intentionally scoped to demonstrate:
- End-to-end applied data science
- Working with noisy, real-world video data
- Spatiotemporal data modeling
- Model uncertainty handling and human feedback loops
- Production-style machine learning system design

This project is not intended to be a fully commercial product.

---

## Example Workflow

1. Upload a game recording
2. Automated computer vision pipeline processes the video
3. Low-confidence events are flagged
4. User reviews and corrects flagged moments
5. Final cleaned statistics are generated and exported

---

## Future Extensions

- Model retraining using corrected labels
- Multi-camera support
- Team color-based player identification
- Advanced tactical analytics
- Near real-time processing

---

## License

This project is for educational and research purposes only.

---

## Author

Built as an applied data science and computer vision project focused on real-world machine learning system design and analytics.
