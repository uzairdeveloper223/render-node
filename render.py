# Aurthor: Uzair Mughal
# Github: https://github.com/uzairdeveloper223
# Date: 2026-05-26
# Description: A render node for Blender that can be run on any Linux system.
# Version: 1.0
# License: MIT


AUTO_INSTALL = False
BLENDER_VERSION = "5.1"

import os
import sys
import subprocess
import time
import re
import urllib.request
import tarfile

BANNER = """
\033[1;33m
░▒▓███████▓▒░░▒▓████████▓▒░▒▓███████▓▒░░▒▓███████▓▒░░▒▓████████▓▒░▒▓███████▓▒░       ░▒▓███████▓▒░ ░▒▓██████▓▒░░▒▓███████▓▒░░▒▓████████▓▒░ 
░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░        
░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░        
░▒▓███████▓▒░░▒▓██████▓▒░ ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓██████▓▒░ ░▒▓███████▓▒░       ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓██████▓▒░   
░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░        
░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓█▓▒░        
░▒▓█▓▒░░▒▓█▓▒░▒▓████████▓▒░▒▓█▓▒░░▒▓█▓▒░▒▓███████▓▒░░▒▓████████▓▒░▒▓█▓▒░░▒▓█▓▒░      ░▒▓█▓▒░░▒▓█▓▒░░▒▓██████▓▒░░▒▓███████▓▒░░▒▓████████▓▒░
\033[0m\033[1;37mCloud Render Station v1.0\033[0m
"""
print(BANNER)

try:
    from google.colab import drive
    try:
        if not os.path.exists('/content/drive/MyDrive'):
            print("\033[1;33mAttempting to mount Google Drive...\033[0m")
            drive.mount('/content/drive')
        else:
            print("\033[1;32mGoogle Drive already mounted.\033[0m")
    except Exception:
        print("\033[1;31m[!] Drive mount failed — continuing in Local-Only mode.\033[0m")
        print("\033[1;33mTip: Run inside a Notebook cell, or click Mount Drive in the sidebar.\033[0m\n")
except ImportError:
    pass

os.system("pip install -q fastapi uvicorn websockets python-multipart > /dev/null")
os.system("apt-get update -qq && apt-get install -y -qq ffmpeg xvfb libgl1-mesa-glx libgl1-mesa-dri > /dev/null 2>&1")
os.system("rm -f cloudflared-linux-amd64.deb")
os.system("wget -q https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb")
os.system("dpkg -i cloudflared-linux-amd64.deb > /dev/null 2>&1")
os.system("rm -f cloudflared-linux-amd64.deb")

os.system("pkill -9 -f Xvfb > /dev/null 2>&1")
os.system("pkill -9 -f blender > /dev/null 2>&1")
os.system("fuser -k 8000/tcp > /dev/null 2>&1")
time.sleep(1)

subprocess.Popen(["Xvfb", ":99", "-screen", "0", "1024x768x24", "+extension", "GLX", "+render", "-noreset"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1)

if AUTO_INSTALL or os.environ.get("AUTO_INSTALL", "False").lower() in ("true", "1") or not sys.stdin.isatty():
    ver = os.environ.get("BLENDER_VERSION", BLENDER_VERSION)
else:
    try:
        ver = input("\033[1;36mEnter Blender version to install (default 5.1.2): \033[0m").strip() or "5.1.2"
    except (EOFError, IOError):
        ver = BLENDER_VERSION

def normalize_version(v):
    parts = v.split(".")
    if len(parts) >= 2:
        return f"{parts[0]}.{parts[1]}"
    if len(parts) == 1 and parts[0].isdigit():
        return f"{parts[0]}.0"
    return v

dir_ver = normalize_version(ver)
base_url = f"https://download.blender.org/release/Blender{dir_ver}/"
print(f"\033[1;33mFetching Blender {ver} release list from Blender{dir_ver}...\033[0m")

files = []
try:
    req = urllib.request.Request(base_url, headers={'User-Agent': 'Mozilla/5.0'})
    html = urllib.request.urlopen(req, timeout=10).read().decode('utf-8')
    files = re.findall(r'blender-([\d.]+)-linux-x64\.tar\.xz', html)
except Exception as e:
    print(f"\033[1;31m[!] Could not fetch release list: {e}\033[0m")

if not files:
    print(f"\033[1;31mNo matching release found in Blender{dir_ver}. Falling back to 5.1.2\033[0m")
    filename = "blender-5.1.2-linux-x64.tar.xz"
    url = "https://download.blender.org/release/Blender5.1/" + filename
else:
    def version_key(v):
        return [int(x) if x.isdigit() else 0 for x in v.split(".")]
    filtered = [f for f in files if f == ver or f.startswith(ver + ".")]
    if not filtered:
        filtered = files
    latest = max(filtered, key=version_key)
    filename = f"blender-{latest}-linux-x64.tar.xz"
    url = base_url + filename
    print(f"\033[1;32mFound latest patch: {latest}\033[0m")

os.makedirs("/content/blender_cloud", exist_ok=True)
archive_path = f"/content/blender_cloud/{filename}"

existing_bins = []
for root, dirs, files_in_dir in os.walk("/content/blender_cloud"):
    if "blender" in files_in_dir:
        candidate = os.path.join(root, "blender")
        if os.path.isfile(candidate):
            existing_bins.append(candidate)

skip_download = False
if existing_bins:
    existing_bin = existing_bins[0]
    try:
        env = os.environ.copy()
        env.pop("LD_PRELOAD", None)
        result = subprocess.run([existing_bin, "--version"], capture_output=True, text=True, timeout=10, env=env)
        installed_ver = result.stdout.splitlines()[0].strip()
        if ver in installed_ver or latest in installed_ver:
            print(f"\033[1;32mBlender {installed_ver} already installed. Skipping download.\033[0m")
            skip_download = True
            BLENDER_BIN = existing_bin
    except Exception:
        pass

if not skip_download:
    for f in os.listdir("/content/blender_cloud"):
        path = os.path.join("/content/blender_cloud", f)
        if os.path.isdir(path):
            import shutil
            shutil.rmtree(path)

    print(f"\033[1;33mDownloading {filename}...\033[0m")
    wget_ret = os.system(
        f'wget -q --show-progress '
        f'--user-agent="Mozilla/5.0 (X11; Linux x86_64) Chrome/120.0" '
        f'-O "{archive_path}" "{url}"'
    )

    if wget_ret != 0 or not os.path.exists(archive_path) or os.path.getsize(archive_path) < 1_000_000:
        print(f"\033[1;31m[!] Download failed (exit {wget_ret}). File may be too small or missing.\033[0m")
        print("\033[1;33mPossible causes:\033[0m")
        print("  • Version not yet available on this mirror")
        print("  • Network issue in your Colab session")
        print("  • Try a different version number")
        if os.path.exists(archive_path):
            os.remove(archive_path)
        sys.exit(1)

    print("\033[1;33mExtracting...\033[0m")
    with tarfile.open(archive_path, "r:xz") as tar:
        tar.extractall(path="/content/blender_cloud", filter='fully_trusted')
    os.remove(archive_path)

    bins = []
    for root, dirs, files_in_dir in os.walk("/content/blender_cloud"):
        if "blender" in files_in_dir:
            candidate = os.path.join(root, "blender")
            if os.path.isfile(candidate):
                bins.append(candidate)

    if not bins:
        print("\033[1;31m[!] Blender binary not found after extraction. Exiting.\033[0m")
        sys.exit(1)

    BLENDER_BIN = bins[0]
    os.chmod(BLENDER_BIN, 0o755)
    print(f"\033[1;32mBlender installed at: {BLENDER_BIN}\033[0m")
else:
    os.chmod(BLENDER_BIN, 0o755)
    print(f"\033[1;32mUsing existing Blender at: {BLENDER_BIN}\033[0m")

APP_CODE = '''
import os
import sys
import json
import time
import re
import zipfile
import asyncio
import shutil
import subprocess
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from pydantic import BaseModel

app = FastAPI()

HOME = Path("/content")
DRIVE_MOUNT = HOME / "drive" / "MyDrive" / "BlenderRenders"
RENDER_DIR = HOME / "renders"
BLENDER_BIN = "''' + BLENDER_BIN + '''"

class JobManager:
    def __init__(self):
        self.jobs = {}
    def create_job(self, job_id, total_frames):
        self.jobs[job_id] = {"logs": [], "clients": [], "status": "pending", "out_dir": "", "total_frames": total_frames, "process": None}
    async def add_log(self, job_id, log):
        if job_id in self.jobs:
            self.jobs[job_id]["logs"].append(log)
            for ws in self.jobs[job_id]["clients"]:
                try: await ws.send_json({"type": "log", "data": log})
                except: pass
    async def send_progress(self, job_id, data):
        if job_id in self.jobs:
            for ws in self.jobs[job_id]["clients"]:
                try: await ws.send_json(data)
                except: pass
    async def update_status(self, job_id, status):
        if job_id in self.jobs:
            self.jobs[job_id]["status"] = status
            for ws in self.jobs[job_id]["clients"]:
                try: await ws.send_json({"type": "status", "data": status})
                except: pass

manager = JobManager()



HTML_CONTENT = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>RENDER NODE v1.0</title>
    <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=\\'http://www.w3.org/2000/svg\\' viewBox=\\'0 0 100 100\\'%3E%3Crect width=\\'100\\' height=\\'100\\' fill=\\'%230a0a0b\\'/%3E%3Cpolygon points=\\'50,15 85,35 85,75 50,95 15,75 15,35\\' fill=\\'none\\' stroke=\\'%23ff6b00\\' stroke-width=\\'8\\' stroke-linejoin=\\'round\\'/%3E%3Ccircle cx=\\'50\\' cy=\\'55\\' r=\\'10\\' fill=\\'%23ff6b00\\'/%3E%3C/svg%3E">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&family=JetBrains+Mono:wght@400&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css">
    <style>
        :root { --bg: #0a0a0b; --surface: #121214; --surface-2: #18181b; --border: #27272a; --primary: #ff6b00; --primary-fade: rgba(255, 107, 0, 0.1); --text-main: #f4f4f5; --text-muted: #71717a; --success: #10b981; --error: #ef4444; --warning: #f59e0b; }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: \\'Inter\\', sans-serif; background: var(--bg); color: var(--text-main); line-height: 1.5; padding: 2rem; }
        .container { max-width: 1100px; margin: 0 auto; }
        header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 2rem; border-bottom: 1px solid var(--border); padding-bottom: 1.5rem; }
        .logo { font-size: 1.25rem; font-weight: 600; display: flex; align-items: center; gap: 0.75rem; color: var(--text-main); }
        .logo i { color: var(--primary); font-size: 1.5rem; }
        .version { font-size: 0.75rem; background: var(--surface-2); color: var(--text-muted); padding: 0.2rem 0.6rem; border-radius: 12px; border: 1px solid var(--border); font-weight: 500; }
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-bottom: 2rem; }
        .card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 1.5rem; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
        .card h2 { font-size: 0.9rem; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-muted); margin-bottom: 1.25rem; display: flex; align-items: center; gap: 0.5rem; font-weight: 500; }
        .card h2 i { color: var(--primary); }
        .tabs { display: flex; gap: 1rem; margin-bottom: 1.5rem; border-bottom: 1px solid var(--border); }
        .tab { padding: 0.5rem 0; color: var(--text-muted); cursor: pointer; border-bottom: 2px solid transparent; transition: 0.2s; font-weight: 500; }
        .tab.active { color: var(--primary); border-bottom: 2px solid var(--primary); }
        .dropzone { border: 2px dashed var(--border); border-radius: 8px; padding: 2.5rem 1rem; text-align: center; cursor: pointer; transition: 0.2s; background: var(--surface-2); }
        .dropzone:hover, .dropzone.dragover { border-color: var(--primary); background: var(--primary-fade); }
        .dropzone i { font-size: 2rem; color: var(--text-muted); margin-bottom: 1rem; }
        .dropzone p { color: var(--text-muted); font-size: 0.9rem; }
        select, input, button { width: 100%; background: var(--surface-2); border: 1px solid var(--border); color: var(--text-main); padding: 0.75rem 1rem; border-radius: 6px; font-family: inherit; font-size: 0.9rem; margin-bottom: 1rem; outline: none; transition: 0.2s; }
        select:focus, input:focus { border-color: var(--primary); }
        .form-group { margin-bottom: 1.25rem; }
        .form-group label { display: block; font-size: 0.8rem; color: var(--text-muted); margin-bottom: 0.5rem; font-weight: 500; }
        .form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
        .btn { background: var(--primary); color: white; border: none; padding: 0.9rem; font-weight: 600; cursor: pointer; display: flex; align-items: center; justify-content: center; gap: 0.5rem; transition: 0.2s; font-size: 0.95rem; }
        .btn:hover { background: #ff8533; transform: translateY(-1px); box-shadow: 0 4px 12px rgba(255,107,0,0.3); }
        .btn:disabled { background: var(--surface-2); color: var(--text-muted); cursor: not-allowed; transform: none; box-shadow: none; }
        .btn-danger { background: var(--error); }
        .btn-danger:hover { background: #dc2626; box-shadow: 0 4px 12px rgba(239,68,68,0.3); }
        .btn-warning { background: var(--warning); color: #000; }
        .btn-warning:hover { background: #d97706; }
        .btn-row { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
        .terminal-card { grid-column: 1 / -1; }
        .terminal { background: #050505; border: 1px solid var(--border); border-radius: 8px; padding: 1.25rem; font-family: \\'JetBrains Mono\\', monospace; font-size: 0.85rem; color: #a1a1aa; height: 200px; overflow-y: auto; white-space: pre-wrap; margin-top: 1rem; border-top: 2px solid var(--primary); }
        .terminal .info { color: #3b82f6; }
        .terminal .success { color: var(--success); }
        .terminal .error { color: var(--error); }
        .terminal .warn { color: var(--warning); }
        .status-badge { display: inline-block; padding: 0.2rem 0.6rem; border-radius: 12px; font-size: 0.75rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; }
        .status-idle { background: var(--surface-2); color: var(--text-muted); border: 1px solid var(--border); }
        .status-rendering { background: var(--primary-fade); color: var(--primary); border: 1px solid var(--primary); animation: pulse 2s infinite; }
        .status-stopped { background: rgba(245, 158, 11, 0.1); color: var(--warning); border: 1px solid var(--warning); }
        .progress-container { width: 100%; background: var(--surface-2); border-radius: 4px; overflow: hidden; margin-bottom: 0.5rem; height: 8px; }
        .progress-bar { height: 100%; background: var(--primary); width: 0%; transition: width 0.2s; }
        .checkbox-group { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 1rem; }
        .checkbox-group input { width: auto; margin: 0; }
        .modal-overlay { position: fixed; inset: 0; background: rgba(0,0,0,0.7); display: none; align-items: center; justify-content: center; z-index: 100; backdrop-filter: blur(4px); }
        .modal { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 2rem; max-width: 400px; width: 90%; box-shadow: 0 20px 40px rgba(0,0,0,0.4); }
        .modal h3 { font-size: 1.1rem; margin-bottom: 0.75rem; color: var(--text-main); }
        .modal p { color: var(--text-muted); font-size: 0.9rem; margin-bottom: 1.5rem; line-height: 1.5; }
        .modal-actions { display: flex; gap: 0.75rem; }
        .modal-actions button { margin: 0; flex: 1; }
        @keyframes pulse { 0% { opacity: 1; } 50% { opacity: 0.6; } 100% { opacity: 1; } }
        @keyframes flash { 0%,100% { background: var(--bg); } 50% { background: var(--primary-fade); } }
        .flash-notify { animation: flash 0.6s ease 3; }
        @media (max-width: 768px) { .grid { grid-template-columns: 1fr; } .form-row { grid-template-columns: 1fr; } .btn-row { grid-template-columns: 1fr; } }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="logo"><i class="fa-solid fa-cube"></i>RENDER NODE<span class="version">v1.0</span></div>
            <div class="status-badge status-idle" id="sysStatus">SYSTEM READY</div>
        </header>

        <div id="renderView" class="view-panel">
            <div class="grid">
                <div class="card">
                    <h2><i class="fa-solid fa-file-import"></i> Project Source</h2>
                    <div class="tabs">
                        <div class="tab active" data-tab="upload"><i class="fa-solid fa-cloud-arrow-up"></i> Upload</div>
                        <div class="tab" data-tab="drive"><i class="fa-brands fa-google-drive"></i> Google Drive</div>
                    </div>
                    <div id="tab-upload">
                        <div class="dropzone" id="dropzone"><i class="fa-solid fa-cloud-arrow-up"></i><p>Drop .blend file here or click to browse</p><input type="file" id="fileInput" accept=".blend" style="display: none;"></div>
                        <div id="uploadStatus" style="margin-top: 1rem; font-size: 0.85rem; color: var(--text-muted);"></div>
                    </div>
                    <div id="tab-drive" style="display: none;">
                        <div class="form-group"><label>Select Blend File from Drive</label><select id="driveSelect"><option value="">Scanning Drive...</option></select></div>
                    </div>
                </div>
                <div class="card">
                    <h2><i class="fa-solid fa-sliders"></i> Render Settings</h2>
                    <div class="form-row">
                        <div class="form-group"><label>Engine</label><select id="engine"><option value="CYCLES">Cycles (Raytraced)</option><option value="BLENDER_EEVEE">Eevee (Realtime)</option></select></div>
                        <div class="form-group"><label>Device</label><select id="device"><option value="OPTIX">OPTIX (GPU)</option><option value="CUDA">CUDA (GPU)</option><option value="CPU">CPU</option></select></div>
                    </div>
                    <div class="form-row">
                        <div class="form-group"><label>Samples</label><input type="number" id="samples" value="128"></div>
                        <div class="form-group"><label>Resolution %</label><input type="number" id="res" value="100"></div>
                    </div>
                    <div class="form-group">
                        <label>FPS</label>
                        <input type="number" id="fps" value="24">
                    </div>
                    <div class="checkbox-group">
                        <input type="checkbox" id="allFrames" checked onchange="toggleFrames()">
                        <label for="allFrames" style="margin:0; cursor:pointer;">Render All Frames</label>
                    </div>
                    <div class="form-row" id="frameRange" style="display: none;">
                        <div class="form-group"><label>Start Frame</label><input type="number" id="startFrame" value="1"></div>
                        <div class="form-group"><label>End Frame</label><input type="number" id="endFrame" value="250"></div>
                    </div>
                    <div class="btn-row" id="actionButtons">
                        <button class="btn" id="renderBtn" onclick="startRender()"><i class="fa-solid fa-play"></i> Start Render</button>
                    </div>
                </div>
                <div class="card terminal-card">
                    <h2 style="display: flex; justify-content: space-between; align-items: center;"><span><i class="fa-solid fa-terminal"></i> Render Output</span><span class="status-badge status-idle" id="jobStatus">IDLE</span></h2>
                    <div style="margin-top: 1rem;">
                        <div style="display: flex; justify-content: space-between; font-size: 0.8rem; color: var(--text-muted); margin-bottom: 0.25rem;">
                            <span>Frame Progress</span><span id="frameText">0/0</span>
                        </div>
                        <div class="progress-container"><div class="progress-bar" id="frameBar"></div></div>
                        <div style="display: flex; justify-content: space-between; font-size: 0.8rem; color: var(--text-muted); margin-bottom: 0.25rem; margin-top: 0.5rem;">
                            <span>Sample Progress</span><span id="sampleText">0/0</span>
                        </div>
                        <div class="progress-container"><div class="progress-bar" id="sampleBar"></div></div>
                    </div>
                    <div class="terminal" id="terminal"></div>
                    <div id="downloadSection" style="display: none; margin-top: 1.5rem; border-top: 1px solid var(--border); padding-top: 1.5rem;">
                        <h2 style="font-size: 0.9rem; text-transform: uppercase; color: var(--text-muted); margin-bottom: 1rem;"><i class="fa-solid fa-download"></i> Export</h2>
                        <div class="form-group">
                            <label>Format</label>
                            <select id="dlFormat">
                                <option value="zip">ZIP Archive (PNG Sequence)</option>
                                <option value="mp4">MP4 Video (H.264)</option>
                            </select>
                        </div>
                        <button class="btn" onclick="download()"><i class="fa-solid fa-download"></i> Download</button>
                    </div>
                </div>
            </div>
        </div>
        </div>
    <div class="modal-overlay" id="stopModal">
        <div class="modal">
            <h3><i class="fa-solid fa-circle-stop" style="color:var(--error)"></i> Stop Render?</h3>
            <p>Partial frames have been rendered. Do you want to keep them for download, or discard everything?</p>
            <div class="modal-actions">
                <button class="btn btn-warning" onclick="confirmStop(true)"><i class="fa-solid fa-box-archive"></i> Keep & Stop</button>
                <button class="btn btn-danger" onclick="confirmStop(false)"><i class="fa-solid fa-trash"></i> Discard</button>
            </div>
        </div>
    </div>
    <div class="modal-overlay" id="reuseModal">
        <div class="modal">
            <h3><i class="fa-solid fa-triangle-exclamation" style="color:var(--warning)"></i> Reuse Existing Frames?</h3>
            <p id="reuseText">Found X already rendered frames for this project. Would you like to reuse them and only render the remaining frames?</p>
            <div class="modal-actions">
                <button class="btn btn-warning" onclick="confirmReuse(true)"><i class="fa-solid fa-arrows-rotate"></i> Reuse & Render Missing</button>
                <button class="btn btn-danger" onclick="confirmReuse(false)"><i class="fa-solid fa-trash"></i> Re-render All</button>
            </div>
        </div>
    </div>
    <script>
        const AUDIO_CTX = new (window.AudioContext || window.webkitAudioContext)();
        function playDoneSound() {
            if (AUDIO_CTX.state === 'suspended') AUDIO_CTX.resume();
            const t = AUDIO_CTX.currentTime;
            const osc1 = AUDIO_CTX.createOscillator();
            const osc2 = AUDIO_CTX.createOscillator();
            const osc3 = AUDIO_CTX.createOscillator();
            const gain = AUDIO_CTX.createGain();
            osc1.connect(gain); osc2.connect(gain); osc3.connect(gain);
            gain.connect(AUDIO_CTX.destination);
            osc1.type = 'sine'; osc2.type = 'sine'; osc3.type = 'triangle';
            osc1.frequency.setValueAtTime(523.25, t);
            osc2.frequency.setValueAtTime(659.25, t + 0.1);
            osc3.frequency.setValueAtTime(783.99, t + 0.2);
            osc1.frequency.exponentialRampToValueAtTime(1046.5, t + 0.5);
            gain.gain.setValueAtTime(0.35, t);
            gain.gain.exponentialRampToValueAtTime(0.001, t + 1.2);
            osc1.start(t); osc2.start(t + 0.1); osc3.start(t + 0.2);
            osc1.stop(t + 1.2); osc2.stop(t + 1.2); osc3.stop(t + 1.2);
        }
        function playStopSound() {
            if (AUDIO_CTX.state === 'suspended') AUDIO_CTX.resume();
            const t = AUDIO_CTX.currentTime;
            const osc = AUDIO_CTX.createOscillator();
            const gain = AUDIO_CTX.createGain();
            osc.connect(gain);
            gain.connect(AUDIO_CTX.destination);
            osc.type = 'sawtooth';
            osc.frequency.setValueAtTime(220, t);
            osc.frequency.exponentialRampToValueAtTime(55, t + 0.5);
            gain.gain.setValueAtTime(0.2, t);
            gain.gain.exponentialRampToValueAtTime(0.001, t + 0.6);
            osc.start(t);
            osc.stop(t + 0.6);
        }
        let currentFile = null, currentJobId = null, detectedStart = 1, detectedEnd = 250, detectedFps = 24, wsConn = null;
        document.querySelectorAll('.tab').forEach(tab => {
            tab.addEventListener('click', () => {
                document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
                tab.classList.add('active');
                document.getElementById('tab-upload').style.display = tab.dataset.tab === 'upload' ? 'block' : 'none';
                document.getElementById('tab-drive').style.display = tab.dataset.tab === 'drive' ? 'block' : 'none';
            });
        });
        function toggleFrames() {
            const checked = document.getElementById('allFrames').checked;
            document.getElementById('frameRange').style.display = checked ? 'none' : 'grid';
            if (checked) { document.getElementById('startFrame').value = detectedStart; document.getElementById('endFrame').value = detectedEnd; }
        }
        async function analyzeFile(filePath) {
            try {
                const res = await fetch('/api/analyze', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ file: filePath }) });
                const data = await res.json();
                detectedStart = data.start; detectedEnd = data.end; detectedFps = data.fps;
                document.getElementById('startFrame').value = detectedStart;
                document.getElementById('endFrame').value = detectedEnd;
                document.getElementById('fps').value = detectedFps;
                log(`Analyzed: Frames ${detectedStart}-${detectedEnd} @ ${detectedFps}fps`, 'info');
            } catch (e) { log('Analysis failed, using defaults.', 'error'); }
        }
        async function scanDrive() {
            try {
                const res = await fetch('/api/drive'); const data = await res.json(); const select = document.getElementById('driveSelect');
                select.innerHTML = '<option value="">Select a file...</option>';
                data.files.forEach(f => { const opt = document.createElement('option'); opt.value = f.path; opt.textContent = f.name; select.appendChild(opt); });
            } catch (e) {}
        }
        scanDrive();
        document.getElementById('driveSelect').addEventListener('change', (e) => { if (e.target.value) { currentFile = e.target.value; analyzeFile(currentFile); } });
        const dropzone = document.getElementById('dropzone'), fileInput = document.getElementById('fileInput');
        dropzone.addEventListener('click', () => fileInput.click());
        dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('dragover'); });
        dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragover'));
        dropzone.addEventListener('drop', e => { e.preventDefault(); dropzone.classList.remove('dragover'); handleFile(e.dataTransfer.files[0]); });
        fileInput.addEventListener('change', e => handleFile(e.target.files[0]));
        async function handleFile(file) {
            if (!file || !file.name.endsWith('.blend')) { log('Please select a valid .blend file', 'error'); return; }
            const formData = new FormData(); formData.append('file', file);
            document.getElementById('uploadStatus').textContent = 'Uploading...';
            const res = await fetch('/api/upload', { method: 'POST', body: formData }); const data = await res.json();
            if (data.success) { currentFile = data.path; document.getElementById('uploadStatus').innerHTML = `<i class="fa-solid fa-check" style="color:var(--success)"></i> Ready: ${data.name}`; analyzeFile(currentFile); }
        }
        function setButtonsRendering() {
            const row = document.getElementById('actionButtons');
            row.innerHTML = `<button class="btn btn-danger" id="stopBtn" onclick="askStop()"><i class="fa-solid fa-stop"></i> Stop Render</button>`;
        }
        function setButtonsIdle() {
            const row = document.getElementById('actionButtons');
            row.innerHTML = `<button class="btn" id="renderBtn" onclick="startRender()"><i class="fa-solid fa-play"></i> Start Render</button>`;
        }
        let pendingConfig = null;
        async function startRender(force = false, reuseExisting = true) {
            if (!currentFile) { log('Please select or upload a .blend file first.', 'error'); return; }
            const config = { 
                file: currentFile, 
                engine: document.getElementById('engine').value, 
                device: document.getElementById('device').value, 
                samples: parseInt(document.getElementById('samples').value), 
                res: parseInt(document.getElementById('res').value), 
                fps: parseInt(document.getElementById('fps').value), 
                start: parseInt(document.getElementById('startFrame').value), 
                end: parseInt(document.getElementById('endFrame').value),
                force: force,
                reuse_existing: reuseExisting
            };
            setButtonsRendering();
            document.getElementById('terminal').innerHTML = '';
            document.getElementById('downloadSection').style.display = 'none';
            document.getElementById('frameBar').style.width = '0%';
            document.getElementById('sampleBar').style.width = '0%';
            const totalFrames = config.end - config.start + 1;
            document.getElementById('frameText').textContent = `Done: 0 | Remaining: ${totalFrames} (0/${totalFrames})`;
            document.getElementById('sampleText').textContent = `0/${config.samples}`;
            log('Initializing render node...', 'info');
            
            const res = await fetch('/api/render', { 
                method: 'POST', 
                headers: { 'Content-Type': 'application/json' }, 
                body: JSON.stringify(config) 
            });
            const data = await res.json();
            
            if (data.status === 'prompt') {
                pendingConfig = config;
                document.getElementById('reuseText').textContent = `Found ${data.existing_count} already rendered frames for this project (out of ${data.total_requested} requested). Would you like to reuse them and only render the remaining frames?`;
                document.getElementById('reuseModal').style.display = 'flex';
                setButtonsIdle();
                log(`Prompted user: ${data.existing_count} existing frames found in target directory.`, 'warn');
                return;
            }
            
            currentJobId = data.job_id; 
            connectWS();
        }
        async function confirmReuse(reuse) {
            document.getElementById('reuseModal').style.display = 'none';
            if (!pendingConfig) return;
            pendingConfig.force = true;
            pendingConfig.reuse_existing = reuse;
            setButtonsRendering();
            log(reuse ? 'Reusing existing frames and rendering missing ones...' : 'Re-rendering all frames from scratch...', 'info');
            const res = await fetch('/api/render', { 
                method: 'POST', 
                headers: { 'Content-Type': 'application/json' }, 
                body: JSON.stringify(pendingConfig) 
            });
            const data = await res.json();
            currentJobId = data.job_id;
            connectWS();
        }
        function askStop() {
            document.getElementById('stopModal').style.display = 'flex';
        }
        async function confirmStop(keep) {
            document.getElementById('stopModal').style.display = 'none';
            if (!currentJobId) return;
            log(keep ? 'Stopping render and keeping partial frames...' : 'Stopping render and discarding partial frames...', 'warn');
            try {
                const res = await fetch(`/api/stop/${currentJobId}?keep=${keep}`, { method: 'POST' });
                const data = await res.json();
                if (data.success) {
                    if (wsConn) { wsConn.close(); wsConn = null; }
                    playStopSound();
                    if (keep) {
                        document.getElementById('downloadSection').style.display = 'block';
                        log('Render stopped. Partial frames are available for download.', 'success');
                    } else {
                        document.getElementById('downloadSection').style.display = 'none';
                        log('Render stopped and partial frames discarded.', 'info');
                    }
                    setButtonsIdle();
                }
            } catch (e) { log('Failed to stop render.', 'error'); }
        }
        function connectWS() {
            const wsProto = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            wsConn = new WebSocket(`${wsProto}//${window.location.host}/ws/${currentJobId}`);
            wsConn.onmessage = (event) => {
                const msg = JSON.parse(event.data);
                if (msg.type === 'log') log(msg.data);
                if (msg.type === 'status') updateStatus(msg.data);
                if (msg.type === 'frame') {
                    const pct = msg.total > 0 ? (msg.current / msg.total) * 100 : 0;
                    document.getElementById('frameBar').style.width = pct + '%';
                    const remaining = Math.max(0, msg.total - msg.current);
                    document.getElementById('frameText').textContent = `Done: ${msg.current} | Remaining: ${remaining} (${msg.current}/${msg.total})`;
                }
                if (msg.type === 'sample') {
                    const pct = msg.total > 0 ? (msg.current / msg.total) * 100 : 0;
                    document.getElementById('sampleBar').style.width = pct + '%';
                    document.getElementById('sampleText').textContent = `${msg.current}/${msg.total}`;
                }
            };
            wsConn.onclose = () => { wsConn = null; };
        }
        function log(text, cls = '') { const terminal = document.getElementById('terminal'); const line = document.createElement('div'); line.className = cls; line.textContent = text; terminal.appendChild(line); terminal.scrollTop = terminal.scrollHeight; }
        function updateStatus(status) {
            const badge = document.getElementById('jobStatus'); badge.className = 'status-badge status-' + status; badge.textContent = status.toUpperCase();
            if (status === 'completed') {
                setButtonsIdle();
                document.getElementById('renderBtn').disabled = false;
                document.getElementById('downloadSection').style.display = 'block';
                playDoneSound();
                document.body.classList.add('flash-notify');
                setTimeout(()=>document.body.classList.remove('flash-notify'), 2000);
            } else if (status === 'failed') {
                setButtonsIdle();
                document.getElementById('renderBtn').disabled = false;
            }
        }
        function download() { const fmt = document.getElementById('dlFormat').value; window.location.href = `/api/download/${currentJobId}?format=${fmt}`; }

    </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def get_ui(): return HTML_CONTENT

@app.get("/api/drive")
async def get_drive():
    files = []
    if DRIVE_MOUNT.exists():
        for p in DRIVE_MOUNT.rglob("*.blend"):
            if not p.name.endswith(".blend1"): files.append({"name": p.name, "path": str(p)})
    return {"files": files}

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    upload_dir = HOME / "uploads"; upload_dir.mkdir(exist_ok=True)
    path = upload_dir / file.filename
    with open(path, "wb") as f: shutil.copyfileobj(file.file, f)
    return {"success": True, "name": file.filename, "path": str(path)}

class AnalyzeReq(BaseModel):
    file: str

@app.post("/api/analyze")
async def analyze_file(req: AnalyzeReq):
    py_script = """
import bpy, json, sys
scene = bpy.context.scene
data = {"start": scene.frame_start, "end": scene.frame_end, "fps": scene.render.fps}
with open(sys.argv[-1], "w") as f:
    json.dump(data, f)
"""
    py_path = Path("/tmp/analyze.py")
    py_path.write_text(py_script)
    out_json = Path("/tmp/analyze_out.json")
    if out_json.exists(): out_json.unlink()
    cmd = [BLENDER_BIN, "-b", req.file, "--python", str(py_path), "--", str(out_json)]
    env = os.environ.copy()
    env.pop("LD_PRELOAD", None)
    env["LIBGL_ALWAYS_SOFTWARE"] = "1"
    env["GALLIUM_DRIVER"] = "llvmpipe"
    env["MESA_GL_VERSION_OVERRIDE"] = "4.5"
    env["MESA_GLSL_VERSION_OVERRIDE"] = "450"
    env["DISPLAY"] = ":99"
    proc = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL, env=env)
    await proc.wait()
    if out_json.exists():
        return JSONResponse(json.loads(out_json.read_text()))
    return JSONResponse({"start": 1, "end": 250, "fps": 24})

class RenderConfig(BaseModel):
    file: str; engine: str; device: str; samples: int; res: int; fps: int; start: int; end: int
    force: bool = False
    reuse_existing: bool = True

@app.post("/api/render")
async def start_render(config: RenderConfig, background_tasks: BackgroundTasks):
    is_drive_mounted = Path("/content/drive/MyDrive").exists()
    blend_stem = Path(config.file).stem
    if is_drive_mounted:
        DRIVE_MOUNT.mkdir(parents=True, exist_ok=True)
        out_dir = DRIVE_MOUNT / blend_stem
    else:
        out_dir = RENDER_DIR / blend_stem
    out_dir.mkdir(parents=True, exist_ok=True)
    
    existing_frames = []
    for f in range(config.start, config.end + 1):
        frame_path = out_dir / f"frame_{f:04d}.png"
        if frame_path.exists() and frame_path.stat().st_size > 0:
            existing_frames.append(f)
            
    if not config.force and len(existing_frames) > 0:
        return JSONResponse({
            "status": "prompt",
            "existing_count": len(existing_frames),
            "total_requested": config.end - config.start + 1
        })
        
    job_id = str(int(time.time()))
    total_frames = config.end - config.start + 1
    manager.create_job(job_id, total_frames)
    manager.jobs[job_id]["out_dir"] = str(out_dir)
    manager.jobs[job_id]["fps"] = config.fps
    manager.jobs[job_id]["start_frame"] = config.start
    manager.jobs[job_id]["end_frame"] = config.end
    
    if config.reuse_existing:
        frames_to_render = sorted(list(set(range(config.start, config.end + 1)) - set(existing_frames)))
    else:
        for f in range(config.start, config.end + 1):
            frame_path = out_dir / f"frame_{f:04d}.png"
            if frame_path.exists():
                try: frame_path.unlink()
                except: pass
        frames_to_render = list(range(config.start, config.end + 1))
        
    if not frames_to_render:
        await manager.update_status(job_id, "completed")
        await manager.add_log(job_id, f"All frames in range {config.start}-{config.end} already exist in {out_dir}. Skipping rendering entirely.")
        return {"job_id": job_id}
        
    ranges = []
    start = frames_to_render[0]
    prev = frames_to_render[0]
    for f in frames_to_render[1:]:
        if f == prev + 1:
            prev = f
        else:
            ranges.append((start, prev))
            start = f
            prev = f
    ranges.append((start, prev))
    
    background_tasks.add_task(run_blender_ranges, job_id, ranges, out_dir, config)
    return {"job_id": job_id}

async def run_blender_ranges(job_id, ranges, out_dir, config):
    await manager.update_status(job_id, "rendering")
    py_script = f"""
import bpy
scene = bpy.data.scenes[bpy.data.scenes.keys()[0]]
if hasattr(scene, 'cycles'): scene.cycles.samples = {config.samples}
scene.render.resolution_percentage = {config.res}
scene.render.fps = {config.fps}
"""
    py_path = Path("/tmp/render_settings.py"); py_path.write_text(py_script)
    
    env = os.environ.copy()
    env.pop("LD_PRELOAD", None)
    env["LIBGL_ALWAYS_SOFTWARE"] = "1"
    env["GALLIUM_DRIVER"] = "llvmpipe"
    env["MESA_GL_VERSION_OVERRIDE"] = "4.5"
    env["MESA_GLSL_VERSION_OVERRIDE"] = "450"
    env["DISPLAY"] = ":99"
    
    total_frames = config.end - config.start + 1
    out_pattern = str(out_dir / "frame_####")
    
    def get_existing_count():
        count = 0
        for f in range(config.start, config.end + 1):
            frame_path = out_dir / f"frame_{f:04d}.png"
            if frame_path.exists() and frame_path.stat().st_size > 0:
                count += 1
        return count

    await manager.send_progress(job_id, {"type": "frame", "current": get_existing_count(), "total": total_frames})
    
    success = True
    try:
        for r_start, r_end in ranges:
            if manager.jobs[job_id].get("killed"):
                break
            
            cmd = [BLENDER_BIN, "-b", config.file, "-noaudio", "-E", config.engine, "--python", str(py_path), "-s", str(r_start), "-e", str(r_end), "-o", out_pattern, "-F", "PNG", "-x", "1", "-a"]
            if config.engine == "CYCLES":
                cmd.extend(["--", "--cycles-device", config.device])
                
            await manager.add_log(job_id, f"Rendering contiguous range: frames {r_start} to {r_end}")
            
            process = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT, env=env)
            manager.jobs[job_id]["process"] = process
            
            while True:
                if manager.jobs[job_id].get("killed"):
                    break
                try:
                    line = await asyncio.wait_for(process.stdout.readline(), timeout=2.0)
                except asyncio.TimeoutError:
                    continue
                if not line:
                    break
                decoded = line.decode('utf-8', errors='ignore').strip()
                frame_match = re.search(r'Saved:.*?(\\d+)\\.(png|exr|jpg|jpeg|bmp|hdr|tiff|tga)', decoded, re.IGNORECASE)
                sample_match = re.search(r'Sample (\\d+)/(\\d+)', decoded)
                if frame_match:
                    await manager.add_log(job_id, decoded)
                    current_done = get_existing_count()
                    await manager.send_progress(job_id, {"type": "frame", "current": current_done, "total": total_frames})
                elif sample_match:
                    current_sample = int(sample_match.group(1)); total_samples = int(sample_match.group(2))
                    await manager.send_progress(job_id, {"type": "sample", "current": current_sample, "total": total_samples})
                elif "Error" in decoded or "Fra:" in decoded:
                    await manager.add_log(job_id, decoded)
                    
            if not manager.jobs[job_id].get("killed"):
                await process.wait()
                if process.returncode != 0:
                    success = False
                    await manager.add_log(job_id, f"Subprocess exited with non-zero status for range {r_start}-{r_end}")
                    break
            else:
                success = False
                break
                
        if not manager.jobs[job_id].get("killed"):
            if success:
                await manager.update_status(job_id, "completed")
            else:
                await manager.update_status(job_id, "failed")
    except Exception as e:
        await manager.add_log(job_id, f"Error: {str(e)}")
        await manager.update_status(job_id, "failed")
    finally:
        manager.jobs[job_id]["process"] = None

@app.post("/api/stop/{job_id}")
async def stop_render(job_id: str, keep: bool = True):
    if job_id not in manager.jobs:
        return JSONResponse({"error": "Job not found"}, 404)
    job = manager.jobs[job_id]
    process = job.get("process")
    if process and process.returncode is None:
        job["killed"] = True
        process.terminate()
        await process.wait()
    job["process"] = None
    if not keep:
        out_dir = Path(job["out_dir"])
        start = job.get("start_frame", 1)
        end = job.get("end_frame", 1)
        if out_dir.exists():
            for f in range(start, end + 1):
                frame_path = out_dir / f"frame_{f:04d}.png"
                if frame_path.exists():
                    try: frame_path.unlink()
                    except: pass
            if not any(out_dir.iterdir()):
                try: out_dir.rmdir()
                except: pass
    await manager.update_status(job_id, "stopped")
    return {"success": True, "kept": keep}

@app.websocket("/ws/{job_id}")
async def websocket_endpoint(websocket: WebSocket, job_id: str):
    await websocket.accept()
    if job_id not in manager.jobs: manager.create_job(job_id, 0)
    manager.jobs[job_id]["clients"].append(websocket)
    for log in manager.jobs[job_id]["logs"]: await websocket.send_json({"type": "log", "data": log})
    await websocket.send_json({"type": "status", "data": manager.jobs[job_id]["status"]})
    try:
        while True: await websocket.receive_text()
    except WebSocketDisconnect: manager.jobs[job_id]["clients"].remove(websocket)

@app.get("/api/download/{job_id}")
async def download(job_id: str, format: str = "zip"):
    if job_id not in manager.jobs: return JSONResponse({"error": "Job not found"}, 404)
    out_dir = Path(manager.jobs[job_id]["out_dir"])
    fps = manager.jobs[job_id].get("fps", 24)
    start_frame = manager.jobs[job_id].get("start_frame", 1)
    end_frame = manager.jobs[job_id].get("end_frame", 1)
    pngs = []
    for f in range(start_frame, end_frame + 1):
        frame_path = out_dir / f"frame_{f:04d}.png"
        if frame_path.exists() and frame_path.stat().st_size > 0:
            pngs.append(frame_path)
            
    if not pngs:
        return JSONResponse({"error": "No rendered frames found in the specified range. Did the render finish successfully?"}, 404)
        
    if format == "mp4":
        mp4_path = HOME / f"render_{job_id}.mp4"
        pattern = str(out_dir / "frame_%04d.png")
        ffmpeg_cmd = [
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-start_number", str(start_frame),
            "-i", pattern,
            "-vframes", str(end_frame - start_frame + 1),
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-crf", "18",
            str(mp4_path)
        ]
        proc = await asyncio.create_subprocess_exec(
            *ffmpeg_cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await proc.communicate()
        if proc.returncode != 0:
            err = stderr.decode('utf-8', errors='ignore')[-500:]
            return JSONResponse({"error": "ffmpeg failed", "details": err}, 500)
        if not mp4_path.exists():
            return JSONResponse({"error": "MP4 file was not created"}, 500)
        return FileResponse(mp4_path, media_type='video/mp4', filename=f"render_{job_id}.mp4")
    else:
        zip_path = HOME / f"render_{job_id}.zip"
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for f in pngs: zf.write(f, f.name)
        return FileResponse(zip_path, media_type='application/zip', filename=f"render_{job_id}.zip")


'''

with open("app.py", "w") as f:
    f.write(APP_CODE)

uvicorn_proc = subprocess.Popen(
    ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"],
    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
)
time.sleep(3)

tunnel_proc = subprocess.Popen(
    ["cloudflared", "tunnel", "--url", "http://localhost:8000"],
    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
)

print("\n\033[1;32m" + "="*55)
print("   RENDER NODE v1.0 - INITIALIZING TUNNEL")
print("="*55 + "\033[0m")
print("Scanning for public URL... (this takes ~10 seconds)\n")

url_found = False
for line in tunnel_proc.stdout:
    if "trycloudflare.com" in line and "https://" in line:
        match = re.search(r'https://[a-zA-Z0-9-]+\.trycloudflare\.com', line)
        if match:
            url = match.group(0)
            print(f"\033[1;32m✅ SUCCESS! Your RENDER NODE is live at:\033[0m")
            print(f"\033[1;36m👉 {url}\033[0m\n")
            print("\033[1;33m⚠️  Keep this cell running to maintain the connection.\033[0m")
            url_found = True
            break

if not url_found:
    print("Could not automatically detect URL. Check cloudflared logs.")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\n\033[1;31mShutting down...\033[0m")
    uvicorn_proc.terminate()
    tunnel_proc.terminate()
    sys.exit(0)