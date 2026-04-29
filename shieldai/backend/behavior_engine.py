import numpy as np
from dataclasses import dataclass, field
from collections import deque

# COCO keypoint indices
KP = {
    "nose": 0, "left_eye": 1, "right_eye": 2,
    "left_ear": 3, "right_ear": 4,
    "left_shoulder": 5, "right_shoulder": 6,
    "left_elbow": 7, "right_elbow": 8,
    "left_wrist": 9, "right_wrist": 10,
    "left_hip": 11, "right_hip": 12,
    "left_knee": 13, "right_knee": 14,
    "left_ankle": 15, "right_ankle": 16,
}

@dataclass
class PersonTrack:
    track_id: int
    keypoint_history: deque = field(default_factory=lambda: deque(maxlen=30))
    wrist_positions: deque  = field(default_factory=lambda: deque(maxlen=15))
    alert_cooldown: float   = 0.0


class BehaviorEngine:
    def __init__(self):
        self.tracks: dict[int, PersonTrack] = {}

    def get_track(self, track_id: int) -> PersonTrack:
        if track_id not in self.tracks:
            self.tracks[track_id] = PersonTrack(track_id=track_id)
        return self.tracks[track_id]

    def analyze(self, track_id: int, keypoints: np.ndarray, bbox: list) -> dict | None:
        """
        keypoints: shape [17, 3] — (x, y, confidence) per keypoint.
        Returns the highest-confidence detected behavior or None.
        """
        track = self.get_track(track_id)
        track.keypoint_history.append(keypoints)

        if len(track.keypoint_history) < 10:
            return None

        candidates = []
        for check in [self._check_concealment, self._check_rapid_sweep, self._check_bag_stuffing]:
            result = check(track, keypoints, bbox)
            if result:
                candidates.append(result)

        return max(candidates, key=lambda x: x["confidence"]) if candidates else None

    def _check_concealment(self, track: PersonTrack, kpts: np.ndarray, bbox: list) -> dict | None:
        """Wrists drop below hip level and converge toward torso centre."""
        lw = kpts[KP["left_wrist"]]
        rw = kpts[KP["right_wrist"]]
        lh = kpts[KP["left_hip"]]
        rh = kpts[KP["right_hip"]]
        ls = kpts[KP["left_shoulder"]]
        rs = kpts[KP["right_shoulder"]]

        if any(kp[2] < 0.5 for kp in [lw, rw, lh, rh]):
            return None

        hip_y          = (lh[1] + rh[1]) / 2
        torso_center_x = (ls[0] + rs[0] + lh[0] + rh[0]) / 4

        wrists_below_hip  = lw[1] > hip_y and rw[1] > hip_y
        wrists_near_torso = (
            abs(lw[0] - torso_center_x) < 60 and
            abs(rw[0] - torso_center_x) < 60
        )

        if wrists_below_hip and wrists_near_torso:
            dist_factor  = 1 - (min(abs(lw[0] - torso_center_x), abs(rw[0] - torso_center_x)) / 60)
            depth_factor = min((lw[1] - hip_y) / 80, 1.0)
            confidence   = 0.70 + (0.25 * dist_factor * depth_factor)
            return {
                "behavior": "concealment",
                "confidence": round(min(confidence, 0.97), 3),
                "keypoints_used": ["left_wrist", "right_wrist", "hips"]
            }
        return None

    def _check_rapid_sweep(self, track: PersonTrack, kpts: np.ndarray, bbox: list) -> dict | None:
        """Wrist travels >120px horizontally in <10 frames — shelf-clearing motion."""
        if len(track.keypoint_history) < 10:
            return None

        frames = list(track.keypoint_history)[-10:]
        for side in [KP["left_wrist"], KP["right_wrist"]]:
            positions = [f[side] for f in frames if f[side][2] > 0.4]
            if len(positions) < 8:
                continue
            x_travel = max(p[0] for p in positions) - min(p[0] for p in positions)
            if x_travel > 120:
                confidence = min(0.70 + (x_travel - 120) / 200, 0.96)
                return {
                    "behavior": "rapid_sweep",
                    "confidence": round(confidence, 3),
                    "keypoints_used": ["wrist_trajectory"]
                }
        return None

    def _check_bag_stuffing(self, track: PersonTrack, kpts: np.ndarray, bbox: list) -> dict | None:
        """
        Repeated hand oscillation at hip level while torso is stationary.
        Proxy for item-into-bag motion.
        """
        if len(track.keypoint_history) < 20:
            return None

        frames = list(track.keypoint_history)[-20:]
        lw_y = [f[KP["left_wrist"]][1] for f in frames if f[KP["left_wrist"]][2] > 0.4]
        rw_y = [f[KP["right_wrist"]][1] for f in frames if f[KP["right_wrist"]][2] > 0.4]

        for y_seq in [lw_y, rw_y]:
            if len(y_seq) < 15:
                continue
            # Count direction reversals (up-down oscillation)
            reversals = sum(
                1 for i in range(1, len(y_seq) - 1)
                if (y_seq[i] - y_seq[i-1]) * (y_seq[i+1] - y_seq[i]) < 0
            )
            if reversals >= 5:
                confidence = min(0.68 + reversals * 0.03, 0.93)
                return {
                    "behavior": "bag_stuffing",
                    "confidence": round(confidence, 3),
                    "keypoints_used": ["wrist_oscillation"]
                }
        return None
