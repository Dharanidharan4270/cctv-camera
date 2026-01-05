# CCTV Surveillance System

A comprehensive CCTV surveillance system with two modes:
1. **People Counter**: Count people crossing a defined line using YOLOv8
2. **Attendance Tracker**: Automatic staff attendance system using face recognition

This FastAPI-based application supports multiple video sources (CCTV cameras, video files, webcams).

## Features

### People Counter Mode
- Real-time people detection and tracking using YOLOv8
- Custom line drawing interface for defining counting boundaries
- Accurate counting with cross-line detection algorithm
- Visual feedback with bounding boxes and track centers

### Attendance Tracker Mode
- Automatic face recognition for staff attendance
- Real-time attendance marking
- Staff enrollment system (webcam or batch image upload)
- Attendance history and reporting
- Visual identification with confidence scores

### Common Features
- Support for multiple video sources (RTSP streams, webcam, video files)
- RESTful API with video streaming endpoint
- Easy mode switching between counter and attendance

## Prerequisites

- Python 3.8 or higher
- OpenCV-compatible video source (webcam, video file, or RTSP stream)
- CMake (for face_recognition library installation)

### Installing CMake

**macOS:**
```bash
brew install cmake
```

**Ubuntu/Debian:**
```bash
sudo apt-get install cmake
```

**Windows:**
Download from [cmake.org](https://cmake.org/download/)

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd cctv
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Setup

### Choose Your Mode

In [app.py](app.py), set the `MODE` variable:
```python
MODE = "attendance"  # For face recognition attendance
# MODE = "counter"   # For people counting
```

---

## Mode 1: People Counter Setup

### Step 1: Define the Counting Line

1. Update the `VIDEO_SOURCE` in [draw_line.py](draw_line.py):
```python
VIDEO_SOURCE = "video.mp4"  # or 0 for webcam, or RTSP URL
```

2. Run the line drawing tool:
```bash
python draw_line.py
```

3. Click and drag to draw a line where you want to count people
4. Press `S` to save, `Q` to quit

### Step 2: Run People Counter

1. Update `VIDEO_SOURCE` in [app.py](app.py)
2. Set `MODE = "counter"`
3. Start the server:
```bash
uvicorn app:app --reload
```

---

## Mode 2: Attendance Tracker Setup

### Step 1: Enroll Staff Members

You have two options to enroll staff:

#### Option A: Batch Enrollment from Images

1. Create a `staff_images` directory:
```bash
mkdir staff_images
```

2. Add staff photos to the directory with format `<name>.jpg`:
```
staff_images/
├── john_doe.jpg
├── jane_smith.jpg
└── alice_johnson.jpg
```

**Photo Guidelines:**
- Clear, front-facing photos
- Good lighting
- Only one face per image
- Supported formats: .jpg, .jpeg, .png

3. Run the enrollment script:
```bash
python enroll_staff.py
```
Select option `1` for batch enrollment.

#### Option B: Individual Enrollment via Webcam

1. Run the enrollment script:
```bash
python enroll_staff.py
```

2. Select option `2` for webcam enrollment
3. Follow on-screen instructions:
   - Enter staff member's name
   - Position face in center
   - Press SPACE to capture
   - Press Q to quit

### Step 2: Run Attendance Tracker

1. Update `VIDEO_SOURCE` in [app.py](app.py):
```python
VIDEO_SOURCE = 0  # For webcam
# VIDEO_SOURCE = "rtsp://user:pass@ip:port"  # For CCTV
```

2. Ensure `MODE = "attendance"` in [app.py](app.py)

3. Start the server:
```bash
uvicorn app:app --reload
```

The system will automatically mark attendance when staff members are recognized!

---

## Usage

Start the FastAPI server:
```bash
uvicorn app:app --reload
```

The API will be available at `http://localhost:8000`

### API Endpoints

#### Common Endpoints

**`GET /`**
System information and available endpoints.

**Response:**
```json
{
  "message": "CCTV Surveillance System API",
  "mode": "attendance",
  "endpoints": {
    "video": "/video",
    "attendance": "/attendance",
    "attendance_summary": "/attendance/summary",
    "attendance_history": "/attendance/history"
  }
}
```

**`GET /video`**
Stream video feed with real-time detection/recognition.

**Usage in HTML:**
```html
<img src="http://localhost:8000/video" />
```

#### People Counter Endpoints (counter mode only)

**`GET /count`**
Get current people count.

**Response:**
```json
{
  "people_count": 42
}
```

#### Attendance Tracker Endpoints (attendance mode only)

**`GET /attendance`**
Get today's attendance records.

**Response:**
```json
{
  "John Doe": {
    "time": "09:15:23",
    "status": "Present"
  },
  "Jane Smith": {
    "time": "09:20:11",
    "status": "Present"
  }
}
```

**`GET /attendance/summary`**
Get attendance summary for today.

**Response:**
```json
{
  "date": "2026-01-05",
  "total_staff": 10,
  "present": 8,
  "absent": 2,
  "attendance_records": { ... }
}
```

**`GET /attendance/history?date=2026-01-05`**
Get attendance history (all dates or specific date).

**Parameters:**
- `date` (optional): Date in YYYY-MM-DD format

**Response:**
```json
{
  "2026-01-05": {
    "John Doe": {
      "time": "09:15:23",
      "status": "Present"
    }
  }
}
```

---

## How It Works

### People Counter Mode

1. **Object Detection**: YOLOv8 detects people in each frame
2. **Object Tracking**: Maintains unique IDs across frames
3. **Line Crossing Detection**: Cross-product algorithm determines line crossing
4. **Counting**: Increments when person crosses from one side to another

### Attendance Tracker Mode

1. **Face Detection**: Detects faces in video frames
2. **Face Recognition**: Compares detected faces with enrolled staff
3. **Attendance Marking**: Automatically marks attendance on first recognition
4. **Record Keeping**: Stores attendance with timestamp in JSON format

### Face Recognition Algorithm

The system uses the [face_recognition](https://github.com/ageitgey/face_recognition) library:
- 128-dimensional face encodings
- Tolerance threshold: 0.6 (adjustable in [attendance_tracker.py](attendance_tracker.py:119))
- HOG (Histogram of Oriented Gradients) face detection model
- Performance optimization: processes every 5th frame

---

## Project Structure

```
cctv/
├── app.py                      # FastAPI application with dual modes
├── counter.py                  # People counter logic with YOLOv8
├── attendance_tracker.py       # Face recognition attendance system
├── enroll_staff.py            # Staff enrollment tool
├── draw_line.py               # Line drawing tool for counter mode
├── requirements.txt           # Python dependencies
├── line.json                  # Saved counting line coordinates
├── face_encodings.pkl         # Enrolled staff face encodings
├── attendance.json            # Attendance records database
├── staff_images/              # Directory for staff photos (create this)
└── video.mp4                  # Sample video (not included)
```

---

## Dependencies

- **fastapi**: Web framework for building the API
- **uvicorn**: ASGI server for running FastAPI
- **ultralytics**: YOLOv8 implementation for people detection
- **opencv-python**: Computer vision and video processing
- **numpy**: Numerical computations
- **face_recognition**: Face recognition library (dlib-based)
- **pillow**: Image processing
- **python-dateutil**: Date/time utilities

---

## Configuration

### People Counter Settings

In [counter.py](counter.py:35-41):
```python
conf=0.5,      # Confidence threshold
iou=0.7,       # Intersection over Union threshold
classes=[0]    # [0] = person class only
```

### Attendance Tracker Settings

In [attendance_tracker.py](attendance_tracker.py):
```python
# Line 119: Face recognition tolerance (lower = stricter)
tolerance=0.6

# Line 22: Frame processing interval (higher = faster, less accurate)
self.face_detection_interval = 5
```

### Frame Size

Default: 1280x720. Modify in respective files:
- [counter.py](counter.py:33)
- [attendance_tracker.py](attendance_tracker.py:89)

---

## Troubleshooting

### Installation Issues

**Issue**: face_recognition installation fails
**Solution**:
- Install CMake first (see Prerequisites)
- On Windows: Install Visual Studio Build Tools
- Try: `pip install --no-cache-dir face_recognition`

**Issue**: dlib installation fails
**Solution**:
```bash
pip install cmake
pip install dlib
pip install face_recognition
```

### People Counter Issues

**Issue**: Line not detected
**Solution**: Run [draw_line.py](draw_line.py) first to create [line.json](line.json)

**Issue**: YOLOv8 model not found
**Solution**: Model downloads automatically on first run (requires internet)

### Attendance Tracker Issues

**Issue**: No faces detected
**Solution**:
- Ensure good lighting
- Face should be clearly visible and front-facing
- Reduce `face_detection_interval` for better detection

**Issue**: Wrong person recognized
**Solution**:
- Lower the `tolerance` value in [attendance_tracker.py](attendance_tracker.py:119)
- Use higher quality enrollment photos
- Ensure only one face per enrollment photo

**Issue**: face_encodings.pkl not found
**Solution**: Run [enroll_staff.py](enroll_staff.py) first to enroll staff

**Issue**: Slow performance
**Solution**:
- Increase `face_detection_interval` (process fewer frames)
- Use lower resolution video
- Consider using GPU acceleration

### Video Source Issues

**Issue**: Video source not accessible
**Solution**:
- Verify file path or RTSP URL
- Check network connectivity for RTSP streams
- Ensure webcam is not used by another application
- Try different video source formats

---

## Security Considerations

- Store attendance data securely
- Implement access control for API endpoints
- Consider encrypting face encodings
- Comply with local privacy laws for face recognition
- Obtain staff consent before enrolling

---

## Performance Tips

1. **Use GPU acceleration**: Install CUDA for faster YOLOv8 inference
2. **Adjust frame processing**: Increase `face_detection_interval` for speed
3. **Optimize video resolution**: Lower resolution = faster processing
4. **Use RTSP over file**: Better for real-time applications

---

## Future Enhancements

- [ ] Database integration (PostgreSQL/MySQL)
- [ ] Web dashboard for attendance management
- [ ] Email notifications for attendance
- [ ] Multiple camera support
- [ ] Advanced analytics and reports
- [ ] Mobile app integration
- [ ] Face mask detection
- [ ] Temperature screening integration

---

## License

This project is open source and available under the MIT License.

## Acknowledgments

- YOLOv8 by [Ultralytics](https://github.com/ultralytics/ultralytics)
- Face Recognition by [Adam Geitgey](https://github.com/ageitgey/face_recognition)
- Built with FastAPI and OpenCV

---

## Support

For issues and questions:
1. Check the Troubleshooting section
2. Review configuration settings
3. Ensure all dependencies are installed correctly
4. Check Python version compatibility (3.8+)

## Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.
