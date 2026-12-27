# Hand tracking with MediaPipe

A desktop camera diagnostic for checking hand landmarks and frame rate before using the camera in a VR prototype.

## Interactive demo

Open [demo.html](demo.html) locally in a browser. Drag the mint fingertip or use the slider to change the gap. The simulation draws 21 landmarks in a 640 × 480 coordinate system. As in the camera script, a distance below 30 pixels activates the trigger. The demo simulates landmarks without using MediaPipe inference or opening a camera.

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

## License

[MIT](LICENSE) for the author’s original contributions only. This permission applies only to original material owned by Vagif Ismayilov. It does not cover other contributors' work, third-party code, competition frameworks, datasets, models, artwork or external services. Their respective terms continue to apply.
