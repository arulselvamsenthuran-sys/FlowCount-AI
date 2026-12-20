import cv2
import numpy as np


def annotate(frame, tracks, line, ins, outs):
    h, w = frame.shape[:2]
    scale = min(1, max(.35, min(h, w) / 1300))
    thick = max(1, round(scale * 3))

    def label(text, x, y, color):
        (tw, th), base = cv2.getTextSize(text, 0, scale, 1)
        x, y = max(0, min(w-tw-8, x)), max(th+5, min(h-base-4, y))
        cv2.rectangle(frame, (x, y-th-5), (x+tw+7, y+base+3), (19, 22, 29), -1)
        cv2.putText(frame, text, (x+3, y), 0, scale, color, 1, cv2.LINE_AA)

    for track in tracks:
        x, y, right, bottom = map(round, track.bounding_box)
        color = [(255, 213, 68), (139, 248, 80), (82, 206, 255),
                 (255, 168, 235)][track.track_id % 4]
        cv2.rectangle(frame, (x, y), (right, bottom), color, thick)
        label(f"ID {track.track_id:02} | {track.confidence:.0%}", x, y-6, color)
        cv2.circle(frame, tuple(map(round, track.bottom_center_point)), thick+2, color, -1)

    a, b = [np.array([round(p.x*(w-1)), round(p.y*(h-1))]) for p in (line.start, line.end)]
    dx, dy = b-a
    mid = (a+b)//2
    normal = np.array([dy, -dx]) * (1 if line.entry == "left" else -1)
    offset = np.rint(normal * min(h, w)*.085/max(1, np.linalg.norm(normal))).astype(int)
    for width, color in [(thick+3, (20, 25, 27)), (thick, (255, 220, 53))]:
        cv2.line(frame, a, b, color, width, cv2.LINE_AA)
        cv2.arrowedLine(frame, mid-offset//2, mid+offset//2, color, width, tipLength=.3)
    label("IN", *(mid+offset), (129, 210, 16))
    label("OUT", *(mid-offset), (120, 115, 255))
    label(f"IN {ins}", 4, round(32*scale), (129, 210, 16))
    label(f"OUT {outs}", 4, round(72*scale)+6, (120, 115, 255))
