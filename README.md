# Render Node

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/uzairdeveloper223/render-node/blob/master/render.ipynb)

Render Node is a high-performance web-based dashboard and headless rendering environment designed to orchestrate Blender rendering jobs programmatically and visually via a clean modern web dashboard.

## Features

- **Non-Interactive Auto-Installation**: Installs any specified major/minor Blender version dynamically without prompting.
- **Smart Patch Resolution**: Automatically resolves and downloads the latest stable patch release for your requested version.
- **Hardware Acceleration Detection**: Automatically queries GPU availability and configures optimal rendering devices (CPU/CUDA/OptiX).
- **Headless Virtual Framebuffer**: Configured with virtual X server (`Xvfb`) and Mesa/llvmpipe soft-rendering fallbacks for rendering Eevee or Cycles seamlessly in headless cloud/container environments (such as Google Colab, RunPod, or AWS).
- **Dedicated Project Folders**: Automatically creates project-specific directories (named after your `.blend` file) in Google Drive (`/content/drive/MyDrive/BlenderRenders/`) to keep assets, rendered frames, and videos neatly organized.
- **Smart Frame Reuse & Recovery**: Automatically detects previously rendered frames in your output folder. If a render is interrupted or re-run, you can choose to skip existing frames and only render missing contiguous ranges, saving massive GPU computing hours.
- **Real-Time Render Telemetry**: Monitor frame progress, sample progress, rendering speed, and logs in real time via WebSockets.
- **Rich Dashboard**: Clean, dark-mode visual interface with Google Drive file browsing, upload area, visual logs, and instant zipped/MP4 downloads.

## Usage

Simply run the script to initialize the server:

```bash
AUTO_INSTALL=True BLENDER_VERSION=5.1 python render.py
```

## Environment Variables

- `AUTO_INSTALL`: Set to `True` to bypass version confirmation prompt and install immediately.
- `BLENDER_VERSION`: Specify your desired Blender version (e.g. `4.2`, `5.1`). If a minor version is given, it auto-resolves to the newest patch version.

## Running in Jupyter or Google Colab

Use the provided `render.ipynb` notebook to automatically query GPU details, download the script, and start the node with a single click. Or click the badge at the top!

