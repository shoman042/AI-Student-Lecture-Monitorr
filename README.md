# AI Student Lecture Monitor

A real-time computer vision system that watches a student through a laptop webcam during an online lecture or study session and reports three kinds of distraction: **phone usage**, **looking away from the screen** and **head down**. It shows the state live in a Streamlit dashboard, raises an alert only when a behavior persists, and computes an **Attention Score** for the session. All video is processed locally; nothing is stored unless you press a download button.

## How it works

| Module | Job | Method |
|---|---|---|
| A | Phone usage | YOLOv8n. A model fine-tuned on a classroom dataset was trained and evaluated, but it never fires on close-up webcam images, so the live demo uses the COCO `cell phone` class. |
| B | Looking away, head down, focused | MediaPipe Face Mesh (head pose and iris position) + Random Forest, with per-user calibration and *residual gaze features* (head rotation minus what the eyes compensate), so moving the head with the eyes on the screen stays `focused`. |
| C | Alerts and score | Probability smoothing, a minimum duration (hold time, default 3 s), and `Attention Score = 100 x (1 - time in alert / valid time)`. |

## Main results

- **Module A, classroom test split (137 images):** full fine-tuning mAP50 0.947 / mAP50-95 0.780, frozen backbone 0.901 / 0.697, no mosaic, flip or color jitter 0.958 / 0.804. Zero-shot COCO scores zero on the classroom `using_phone` boxes (they surround the student, not the phone).
- **Module A, webcam domain gap (1,998 images, 459 labeled phone):** the fine-tuned models detect 0 of 459; COCO `cell phone` detects 80% at confidence 0.25 (precision 0.98).
- **Module B, leave-one-person-out macro-F1:** 0.806 without calibration, 0.880 with per-user calibration. Residual gaze features raised the `focused` rate on a new head-moving person from 0.34 to 0.90, at a cost of 0.025 macro-F1 on the held-out test person.
- **Live guided sessions (one user, two per model, hold 3 s):** the residual model detected 4 of 4 events in time in both sessions with one false alarm in total; the earlier model's `head_down` alerts came after the event had ended.

Limits: few participants, one user in the live evaluation, scripted behaviors. See the documentation for all tables, ablations and caveats.

## Repository layout

```
src/
  data/        dataset preparation, leakage-free splits, checks, webcam recorder
  detection/   eval_yolo.py  (test split and webcam domain gap)
  gaze_pose/   features, training, ablations, leave-one-person-out, residual model
  temporal/    pipeline.py (recording and evaluation), live_test.py (plain live test),
               analyze_run.py, eval_events.py, replay_alerts.py, hold_sweep.py
  app/         dashboard.py (Streamlit UI), engine.py (monitoring logic)
notebooks/     Colab notebook used to train YOLO (full fine-tuning and ablations)
experiments/   YOLO weights and training curves, Module B models
reports/       result tables (csv) and recorded live sessions
data/splits/   fixed split files; data/features/ extracted gaze features
docs/          project documentation
```

## Setup

```
python -m venv .venv
.venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```
streamlit run src/app/dashboard.py                 # dashboard in the browser
python -W ignore src/temporal/live_test.py --debug  # plain live test, saves nothing
```
Press **q** to quit and **c** to recalibrate (keyboard language must be English). For the first 8 seconds sit still and look at the screen center (calibration). The default Module B model is `experiments/gaze_clf3_resid.joblib`.

Evaluation session with on-screen instructions and automatic ground truth:
```
python -W ignore src/temporal/pipeline.py --guided --debug --tag g1
python src/temporal/eval_events.py reports/pipeline/live__g1 reports/pipeline/live__g1/gt.csv
```

## Reproduce the experiments

The data is **not included**: the classroom dataset must be downloaded from Roboflow Universe (project and license: see `data/README.md`), and the webcam images are private (they show people). The split files in `data/splits/` list exactly which images were used.

1. **Data preparation (classroom dataset):** `src/data/split_roboflow_blocks.py`, then `src/data/build_yolo_dataset.py`; leakage checks: `check_leakage.py`, `check_split_lists.py`, `check_frame_gaps.py` (options are in each script's header).
2. **YOLO training (Colab, T4):** `notebooks/` (full fine-tuning, frozen backbone, no augmentation; seed 42).
3. **YOLO evaluation:** `python src/detection/eval_yolo.py test` and `... webcam`.
4. **Module B:** `extract_features.py`, `extract_features_v2.py`, `train_b3.py`, `lopo_residual.py`, `train_b3_residual.py` in `src/gaze_pose/`.
5. **Live evaluation:** `pipeline.py --guided`, `eval_events.py`, `hold_sweep.py` in `src/temporal/`.

All random seeds are fixed (42).

## Privacy and ethics

Video is processed locally and not stored by the dashboard or by `live_test.py`; the webcam dataset was recorded with the consent of the participants and is not published. The system measures visible behavior, not attention or understanding (looking away can be thinking), so it is meant as a self-study aid, not a tool for monitoring or grading other people.

## Limitations

Small participant pool; the live evaluation used one person who is also in the training data; one calibrated user per session; the phone detector can fire on small objects such as pens or glasses; fairness across lighting, glasses, headscarves and skin tones was not measured.

## Acknowledgements

Ultralytics YOLO, MediaPipe, scikit-learn, Streamlit, and the Roboflow Universe classroom-behavior dataset (see `data/README.md` for its license).
