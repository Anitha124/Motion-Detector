import cv2
import time
import pandas as pd
from datetime import datetime

# First frame (for comparison)
first_frame = None

# Status list to track motion (1 = movement, 0 = no movement)
status_list = [None, None]

# Times when motion starts/ends
times = []

# DataFrame to store start and end times
df = pd.DataFrame(columns=["Start", "End"])

video = cv2.VideoCapture(0)

while True:
    check, frame = video.read()
    status = 0

    # Convert to grayscale and blur
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (21, 21), 0)

    if first_frame is None:
        first_frame = gray
        continue

    # Difference between first frame and current frame
    delta_frame = cv2.absdiff(first_frame, gray)

    # Threshold to highlight changes
    thresh_delta = cv2.threshold(delta_frame, 30, 255, cv2.THRESH_BINARY)[1]
    thresh_delta = cv2.dilate(thresh_delta, None, iterations=2)

    # Find contours
    contours, _ = cv2.findContours(thresh_delta.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for contour in contours:
        if cv2.contourArea(contour) < 10000:  # Ignore small movements
            continue
        status = 1
        (x, y, w, h) = cv2.boundingRect(contour)
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 3)

    status_list.append(status)
    status_list = status_list[-2:]

    # Record times when status changes
    if status_list[-1] == 1 and status_list[-2] == 0:
        times.append(datetime.now())
    if status_list[-1] == 0 and status_list[-2] == 1:
        times.append(datetime.now())

    cv2.imshow("Gray Frame", gray)
    cv2.imshow("Delta Frame", delta_frame)
    cv2.imshow("Threshold Frame", thresh_delta)
    cv2.imshow("Color Frame", frame)

    key = cv2.waitKey(1)
    if key == ord("q"):  # Quit when 'q' is pressed
        if status == 1:
            times.append(datetime.now())
        break

print(status_list)
print(times)

# Build DataFrame using pd.concat (since .append is removed in pandas 2.x)
for i in range(0, len(times), 2):
    df = pd.concat([df, pd.DataFrame([{"Start": times[i], "End": times[i + 1]}])], ignore_index=True)

# Save to CSV
df.to_csv("Times.csv")

video.release()
cv2.destroyAllWindows()