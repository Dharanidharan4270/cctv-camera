import cv2
import face_recognition
import pickle
import os
from pathlib import Path

ENCODINGS_FILE = "face_encodings.pkl"
STAFF_IMAGES_DIR = "staff_images"


def enroll_from_images():
    """Enroll staff members from images in the staff_images directory"""

    # Create staff_images directory if it doesn't exist
    Path(STAFF_IMAGES_DIR).mkdir(exist_ok=True)

    # Check if directory has images
    image_files = list(Path(STAFF_IMAGES_DIR).glob("*"))
    image_files = [f for f in image_files if f.suffix.lower() in ['.jpg', '.jpeg', '.png']]

    if not image_files:
        print(f"⚠️ No images found in '{STAFF_IMAGES_DIR}' directory")
        print(f"📁 Please add staff images with format: <staff_name>.jpg")
        print(f"   Example: john_doe.jpg, jane_smith.jpg")
        return

    known_encodings = []
    known_names = []

    print(f"🔍 Processing {len(image_files)} staff images...")
    print("-" * 50)

    for image_path in image_files:
        # Get staff name from filename (without extension)
        staff_name = image_path.stem.replace("_", " ").title()

        print(f"Processing: {staff_name}...")

        # Load image
        image = face_recognition.load_image_file(str(image_path))

        # Find face encodings
        face_encodings = face_recognition.face_encodings(image)

        if len(face_encodings) == 0:
            print(f"  ❌ No face detected in {image_path.name}")
            continue
        elif len(face_encodings) > 1:
            print(f"  ⚠️ Multiple faces detected in {image_path.name}, using first face")

        # Use the first face encoding
        known_encodings.append(face_encodings[0])
        known_names.append(staff_name)
        print(f"  ✅ Successfully enrolled {staff_name}")

    if known_encodings:
        # Save encodings to pickle file
        data = {
            "encodings": known_encodings,
            "names": known_names
        }

        with open(ENCODINGS_FILE, "wb") as f:
            pickle.dump(data, f)

        print("-" * 50)
        print(f"✅ Successfully enrolled {len(known_names)} staff members!")
        print(f"📦 Encodings saved to: {ENCODINGS_FILE}")
        print("\nEnrolled staff:")
        for i, name in enumerate(known_names, 1):
            print(f"  {i}. {name}")
    else:
        print("❌ No faces were successfully enrolled")


def enroll_from_webcam():
    """Enroll a staff member using webcam"""
    print("📷 Webcam Enrollment Mode")
    print("-" * 50)

    staff_name = input("Enter staff member's name: ").strip()
    if not staff_name:
        print("❌ Name cannot be empty")
        return

    # Initialize webcam
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("❌ Could not open webcam")
        return

    print("\n📸 Instructions:")
    print("  - Position face in the center")
    print("  - Ensure good lighting")
    print("  - Press SPACE to capture")
    print("  - Press Q to quit")
    print()

    face_encoding = None

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Convert to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        # Find faces
        face_locations = face_recognition.face_locations(rgb_frame)

        # Draw rectangles around faces
        for (top, right, bottom, left) in face_locations:
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)

        # Display face count
        cv2.putText(
            frame,
            f"Faces detected: {len(face_locations)}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        cv2.putText(
            frame,
            "Press SPACE to capture, Q to quit",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2
        )

        cv2.imshow("Enroll Staff - Webcam", frame)

        key = cv2.waitKey(1) & 0xFF

        # Capture on SPACE
        if key == ord(' '):
            if len(face_locations) == 1:
                face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
                if face_encodings:
                    face_encoding = face_encodings[0]
                    print(f"✅ Face captured for {staff_name}")
                    break
            elif len(face_locations) == 0:
                print("❌ No face detected. Try again.")
            else:
                print("⚠️ Multiple faces detected. Ensure only one person is in frame.")

        # Quit on Q
        elif key == ord('q'):
            print("❌ Enrollment cancelled")
            cap.release()
            cv2.destroyAllWindows()
            return

    cap.release()
    cv2.destroyAllWindows()

    if face_encoding is not None:
        # Load existing encodings if available
        if os.path.exists(ENCODINGS_FILE):
            with open(ENCODINGS_FILE, "rb") as f:
                data = pickle.load(f)
                known_encodings = data["encodings"]
                known_names = data["names"]
        else:
            known_encodings = []
            known_names = []

        # Add new encoding
        known_encodings.append(face_encoding)
        known_names.append(staff_name)

        # Save updated encodings
        data = {
            "encodings": known_encodings,
            "names": known_names
        }

        with open(ENCODINGS_FILE, "wb") as f:
            pickle.dump(data, f)

        print(f"✅ Successfully enrolled {staff_name}")
        print(f"📦 Total staff members: {len(known_names)}")


def list_enrolled_staff():
    """List all enrolled staff members"""
    if not os.path.exists(ENCODINGS_FILE):
        print("⚠️ No staff members enrolled yet")
        return

    with open(ENCODINGS_FILE, "rb") as f:
        data = pickle.load(f)
        names = data["names"]

    print(f"\n📋 Enrolled Staff Members ({len(names)}):")
    print("-" * 50)
    for i, name in enumerate(names, 1):
        print(f"  {i}. {name}")


def main():
    print("=" * 50)
    print("    STAFF ENROLLMENT SYSTEM")
    print("=" * 50)
    print("\nOptions:")
    print("  1. Enroll from images (batch)")
    print("  2. Enroll using webcam (single)")
    print("  3. List enrolled staff")
    print("  4. Exit")
    print()

    choice = input("Select option (1-4): ").strip()

    if choice == "1":
        enroll_from_images()
    elif choice == "2":
        enroll_from_webcam()
    elif choice == "3":
        list_enrolled_staff()
    elif choice == "4":
        print("👋 Goodbye!")
    else:
        print("❌ Invalid option")


if __name__ == "__main__":
    main()
