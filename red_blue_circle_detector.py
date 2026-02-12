import cv2
import numpy as np


def nothing(_):
    pass


def create_trackbars():
    cv2.namedWindow("Controls", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("Controls", 520, 760)

    # Red range 1 (low hue side)
    cv2.createTrackbar("R1 H min", "Controls", 0, 179, nothing)
    cv2.createTrackbar("R1 H max", "Controls", 10, 179, nothing)
    cv2.createTrackbar("R1 S min", "Controls", 120, 255, nothing)
    cv2.createTrackbar("R1 S max", "Controls", 255, 255, nothing)
    cv2.createTrackbar("R1 V min", "Controls", 70, 255, nothing)
    cv2.createTrackbar("R1 V max", "Controls", 255, 255, nothing)

    # Red range 2 (high hue side)
    cv2.createTrackbar("R2 H min", "Controls", 160, 179, nothing)
    cv2.createTrackbar("R2 H max", "Controls", 179, 179, nothing)
    cv2.createTrackbar("R2 S min", "Controls", 120, 255, nothing)
    cv2.createTrackbar("R2 S max", "Controls", 255, 255, nothing)
    cv2.createTrackbar("R2 V min", "Controls", 70, 255, nothing)
    cv2.createTrackbar("R2 V max", "Controls", 255, 255, nothing)

    # Blue range
    cv2.createTrackbar("B H min", "Controls", 90, 179, nothing)
    cv2.createTrackbar("B H max", "Controls", 130, 179, nothing)
    cv2.createTrackbar("B S min", "Controls", 100, 255, nothing)
    cv2.createTrackbar("B S max", "Controls", 255, 255, nothing)
    cv2.createTrackbar("B V min", "Controls", 50, 255, nothing)
    cv2.createTrackbar("B V max", "Controls", 255, 255, nothing)

    # Detection filtering and distance scaling
    cv2.createTrackbar("Min area", "Controls", 500, 20000, nothing)
    cv2.createTrackbar("Circularity x100", "Controls", 60, 100, nothing)
    cv2.createTrackbar("Dist scale", "Controls", 10000, 50000, nothing)


def get_trackbar_values():
    values = {
        "r1": (
            np.array(
                [
                    cv2.getTrackbarPos("R1 H min", "Controls"),
                    cv2.getTrackbarPos("R1 S min", "Controls"),
                    cv2.getTrackbarPos("R1 V min", "Controls"),
                ]
            ),
            np.array(
                [
                    cv2.getTrackbarPos("R1 H max", "Controls"),
                    cv2.getTrackbarPos("R1 S max", "Controls"),
                    cv2.getTrackbarPos("R1 V max", "Controls"),
                ]
            ),
        ),
        "r2": (
            np.array(
                [
                    cv2.getTrackbarPos("R2 H min", "Controls"),
                    cv2.getTrackbarPos("R2 S min", "Controls"),
                    cv2.getTrackbarPos("R2 V min", "Controls"),
                ]
            ),
            np.array(
                [
                    cv2.getTrackbarPos("R2 H max", "Controls"),
                    cv2.getTrackbarPos("R2 S max", "Controls"),
                    cv2.getTrackbarPos("R2 V max", "Controls"),
                ]
            ),
        ),
        "b": (
            np.array(
                [
                    cv2.getTrackbarPos("B H min", "Controls"),
                    cv2.getTrackbarPos("B S min", "Controls"),
                    cv2.getTrackbarPos("B V min", "Controls"),
                ]
            ),
            np.array(
                [
                    cv2.getTrackbarPos("B H max", "Controls"),
                    cv2.getTrackbarPos("B S max", "Controls"),
                    cv2.getTrackbarPos("B V max", "Controls"),
                ]
            ),
        ),
        "min_area": max(1, cv2.getTrackbarPos("Min area", "Controls")),
        "circularity": cv2.getTrackbarPos("Circularity x100", "Controls") / 100.0,
        "dist_scale": max(1, cv2.getTrackbarPos("Dist scale", "Controls")),
    }
    return values


def clean_mask(mask):
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=1)
    return mask


def detect_and_draw(frame, mask, color_name, draw_color, min_area, min_circularity, dist_scale):
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    for contour in contours:
        area = cv2.contourArea(contour)
        if area < min_area:
            continue

        perimeter = cv2.arcLength(contour, True)
        if perimeter <= 0:
            continue
        circularity = 4.0 * np.pi * area / (perimeter * perimeter)
        if circularity < min_circularity:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        cx = x + w // 2
        cy = y + h // 2

        # Area-based rough distance estimate: larger area => closer object.
        distance = dist_scale / np.sqrt(area)

        cv2.rectangle(frame, (x, y), (x + w, y + h), draw_color, 2)
        cv2.circle(frame, (cx, cy), 4, draw_color, -1)

        label = f"{color_name} ({cx},{cy}) d={distance:.1f}"
        cv2.putText(
            frame,
            label,
            (x, max(20, y - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            draw_color,
            2,
            cv2.LINE_AA,
        )


def main():
    create_trackbars()
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Cannot open webcam.")
        return

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        v = get_trackbar_values()

        red_mask_1 = cv2.inRange(hsv, v["r1"][0], v["r1"][1])
        red_mask_2 = cv2.inRange(hsv, v["r2"][0], v["r2"][1])
        red_mask = cv2.bitwise_or(red_mask_1, red_mask_2)
        blue_mask = cv2.inRange(hsv, v["b"][0], v["b"][1])

        red_mask = clean_mask(red_mask)
        blue_mask = clean_mask(blue_mask)

        detect_and_draw(
            frame,
            red_mask,
            "Red",
            (0, 0, 255),
            v["min_area"],
            v["circularity"],
            v["dist_scale"],
        )
        detect_and_draw(
            frame,
            blue_mask,
            "Blue",
            (255, 0, 0),
            v["min_area"],
            v["circularity"],
            v["dist_scale"],
        )

        cv2.imshow("Frame", frame)
        cv2.imshow("Red Mask", red_mask)
        cv2.imshow("Blue Mask", blue_mask)

        # Press q to quit.
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
