# Hand tracking with MediaPipe

A desktop camera diagnostic for checking hand landmarks and frame rate before using the camera in a VR prototype.

```mermaid
flowchart LR
    Camera --> OpenCV --> Hands[MediaPipe Hands] --> Overlay
```

## Run with Python 3.12

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python vr_camera_test.py --camera 0
```

Choose the device index with `--camera`. Press Q to close the window. The test simulates an unavailable device and checks that capture and tracking resources are released. Live tracking requires a webcam and a graphical desktop.
