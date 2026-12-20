# How the profile graphics are made

Each folder holds the Python scripts that generated the graphics in `assets/`.

- `hero`: the top film. YOLOX-s (ONNX) and MediaPipe pose and segmentation run on frames of my portfolio film, then the scan bar switches between the views.
- `cards`: the project cards built from real demo footage.
- `svg`: the animated SVG cards, section titles, buttons and toolkit.
- `main`: builds `README.md` and checks the page in a browser.

`DESIGN_PLAN.md` is the shared design spec: colours, fonts and motion rules.
