# Optional MediaPipe Pose Model Directory

Place `pose_landmarker_lite.task` in this folder (`models/pose_landmarker_lite.task`) to enable 33-point MediaPipe `PoseLandmarker` skeleton & shoulder-angle detection during photo analysis.

## Download Official MediaPipe Pose Model

Download the official MediaPipe Pose Landmarker (Lite) model from Google's MediaPipe model storage:

```powershell
Invoke-WebRequest -Uri "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task" -OutFile "models\pose_landmarker_lite.task"
```

Or specify a custom path in `.env`:

```env
MEDIAPIPE_POSE_MODEL=C:\path\to\pose_landmarker_lite.task
```

If no `.task` model file is present, PhotoMate AI automatically uses its built-in **OpenCV Subject & Framing Detector** fallback.
