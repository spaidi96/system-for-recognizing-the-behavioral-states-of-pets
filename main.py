import os
import shutil
import uvicorn
import time
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import StreamingResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from video_processor import VideoProcessor

# Ініціалізація
app       = FastAPI(title="Pet Behavior Recognition System")
processor = VideoProcessor(model_path='models/best.pt')
templates = Jinja2Templates(directory="templates")

app.mount("/static", StaticFiles(directory="static"), name="static")

os.makedirs("temp",   exist_ok=True)
os.makedirs("models", exist_ok=True)


# ── Endpoints ──────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Головна сторінка інтерфейсу користувача."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/video_feed")
async def video_feed():
    """MJPEG-потік оброблених кадрів."""
    return StreamingResponse(
        processor.generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    """Завантаження відеофайлу для обробки."""
    temp_path = f"temp/{file.filename}"
    with open(temp_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    processor.set_source(temp_path)
    return JSONResponse({"status": "ok", "filename": file.filename})


@app.get("/camera")
async def start_camera():
    """Підключення веб-камери."""
    processor.set_source(0)
    return JSONResponse({"status": "ok", "source": "camera"})


@app.get("/stop")
async def stop():
    """Зупинка обробки відео."""
    processor.stop()
    return JSONResponse({"status": "stopped"})


@app.get("/decision")
async def get_decision():
    decision = processor.decision.get_decision()
    timestamp = time.strftime("%H:%M:%S")
    print(f"[{timestamp}] GET /decision → "
          f"state={decision['state']}, command={decision['command']}, "
          f"confidence={decision['confidence']}")
    return JSONResponse(decision)




# ── Запуск ─────────────────────────────────────────────────

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
