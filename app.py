from fastapi import FastAPI, Query
from fastapi.responses import StreamingResponse, JSONResponse
import cv2

from counter import PeopleCounter
from attendance_tracker import AttendanceTracker

app = FastAPI(title="CCTV Surveillance System")

# Change this:
VIDEO_SOURCE = "video.mp4"
# VIDEO_SOURCE = 0
# VIDEO_SOURCE = "rtsp://user:pass@ip:port"

# Choose mode: "counter" or "attendance"
MODE = "attendance"  # Change to "counter" for people counting mode

if MODE == "attendance":
    tracker = AttendanceTracker(VIDEO_SOURCE)
else:
    counter = PeopleCounter(VIDEO_SOURCE)


def generate_frames():
    while True:
        if MODE == "attendance":
            frame = tracker.get_frame()
        else:
            frame = counter.get_frame()

        if frame is None:
            break

        _, buffer = cv2.imencode(".jpg", frame)
        frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" +
            frame_bytes +
            b"\r\n"
        )


@app.get("/")
def root():
    return {
        "message": "CCTV Surveillance System API",
        "mode": MODE,
        "endpoints": {
            "video": "/video",
            "count": "/count" if MODE == "counter" else None,
            "attendance": "/attendance" if MODE == "attendance" else None,
            "attendance_summary": "/attendance/summary" if MODE == "attendance" else None,
            "attendance_history": "/attendance/history" if MODE == "attendance" else None
        }
    }


@app.get("/video")
def video_feed():
    """Stream video feed with detection/recognition"""
    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.get("/count")
def get_count():
    """Get people count (only available in counter mode)"""
    if MODE != "counter":
        return JSONResponse({"error": "Counter mode is not active"}, status_code=400)
    return JSONResponse({"people_count": counter.get_count()})


@app.get("/attendance")
def get_attendance():
    """Get today's attendance records"""
    if MODE != "attendance":
        return JSONResponse({"error": "Attendance mode is not active"}, status_code=400)
    return JSONResponse(tracker.attendance_today)


@app.get("/attendance/summary")
def get_attendance_summary():
    """Get attendance summary for today"""
    if MODE != "attendance":
        return JSONResponse({"error": "Attendance mode is not active"}, status_code=400)
    return JSONResponse(tracker.get_attendance_summary())


@app.get("/attendance/history")
def get_attendance_history(date: str = Query(None, description="Date in YYYY-MM-DD format")):
    """Get attendance history (all dates or specific date)"""
    if MODE != "attendance":
        return JSONResponse({"error": "Attendance mode is not active"}, status_code=400)

    all_attendance = tracker.get_all_attendance()

    if date:
        if date in all_attendance:
            return JSONResponse({date: all_attendance[date]})
        else:
            return JSONResponse({"error": f"No attendance records found for {date}"}, status_code=404)

    return JSONResponse(all_attendance)
