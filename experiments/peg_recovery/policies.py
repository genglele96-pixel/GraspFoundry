"""Deterministic peg commands in millimeters relative to the estimated hole."""

from collections import deque
from math import ceil, isfinite, sqrt

import numpy as np


INSERT_STEP_MM = 2.0
RETRACT_STEP_MM = 3.0
LATERAL_STEP_MM = 2.0
SAFE_X_MM = -6.0
RETRACT_TARGET_X_MM = -8.0
POSITION_TOLERANCE_MM = 0.4
INSERT_HOLD_TICKS = 10
REPOSITION_HOLD_TICKS = 8

FORCE_THRESHOLD_N = 3.0
STALL_TICKS = 12
STALL_MIN_PROGRESS_MM = 1.5

_DIAGONAL = sqrt(0.5)
_SEARCH_DIRECTIONS = (
    (1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0),
    (_DIAGONAL, _DIAGONAL), (-_DIAGONAL, -_DIAGONAL),
    (-_DIAGONAL, _DIAGONAL), (_DIAGONAL, -_DIAGONAL),
)
SEARCH_OFFSETS_MM = ((0.0, 0.0),) + tuple(
    (radius * y, radius * z)
    for radius in (3.0, 6.0, 9.0)
    for y, z in _SEARCH_DIRECTIONS
)


class InsertionPolicy:
    def __init__(self, method: str, depth_mm: float, force_threshold_n: float):
        self.method = method
        self.depth_mm = depth_mm
        self.force_threshold_n = force_threshold_n
        self.max_insert_ticks = (
            ceil((depth_mm - RETRACT_TARGET_X_MM) / INSERT_STEP_MM) + INSERT_HOLD_TICKS
        )
        self.phase = "insert"
        self.attempt = 1
        self.recoveries = 0
        self.force_recoveries = 0
        self._insert_ticks = 0
        self._target_x = 0.0
        self._target_lateral = np.zeros(2)
        self._reposition_ticks = 0
        self._previous_x = None
        self._stall_progress = deque(maxlen=STALL_TICKS)

    def next_target(self, tcp_mm: np.ndarray, force_n: float) -> np.ndarray:
        """Consume the previous tick's TCP and force, then emit one absolute target."""
        x = float(tcp_mm[0])
        if self.phase == "insert":
            if self.method == "direct":
                return self._insert(x)
            blocked = self.method == "contact_recovery" and self._contact_stall(x, force_n)
            if blocked or self._insert_ticks >= self.max_insert_ticks:
                self.phase = "retract"
                self.recoveries += 1
                self.force_recoveries += int(blocked)
                self._target_x = x
                self._target_lateral = np.array(tcp_mm[1:], dtype=float, copy=True)
                return self._retract()
            return self._insert(x)

        if self.phase == "retract":
            if x > SAFE_X_MM:
                return self._retract()
            self.phase = "reposition"
            self._target_x = RETRACT_TARGET_X_MM
            self._target_lateral = np.array(tcp_mm[1:], dtype=float, copy=True)
            self._reposition_ticks = 0

        # Move laterally only after the TCP has reached the safe plane.
        if x > SAFE_X_MM:
            return np.array([self._target_x, *self._target_lateral])
        next_offset = np.asarray(SEARCH_OFFSETS_MM[self.attempt % len(SEARCH_OFFSETS_MM)])
        # Advance the command, so persistent tracking error cannot move the goal.
        lateral_delta = next_offset - self._target_lateral
        distance = np.linalg.norm(lateral_delta)
        if distance > LATERAL_STEP_MM:
            self._target_lateral += LATERAL_STEP_MM / distance * lateral_delta
            return np.array([self._target_x, *self._target_lateral])
        if self._reposition_ticks < REPOSITION_HOLD_TICKS:
            self._target_lateral = next_offset
            self._reposition_ticks += 1
            return np.array([self._target_x, *self._target_lateral])

        self.attempt += 1
        self.phase = "insert"
        self._insert_ticks = 0
        self._previous_x = None
        self._stall_progress.clear()
        return self._insert(x)

    def _insert(self, x: float) -> np.ndarray:
        self._previous_x = x
        self._target_x = min(self.depth_mm, self._target_x + INSERT_STEP_MM)
        self._insert_ticks += 1
        lateral_offset = SEARCH_OFFSETS_MM[(self.attempt - 1) % len(SEARCH_OFFSETS_MM)]
        return np.array([self._target_x, *lateral_offset])

    def _contact_stall(self, x: float, force_n: float) -> bool:
        # An unmet forward target still commands a push at the insertion depth.
        if (
            self._previous_x is None
            or self._target_x - x <= POSITION_TOLERANCE_MM
            or not force_n >= self.force_threshold_n
        ):
            self._stall_progress.clear()
            return False
        self._stall_progress.append(x - self._previous_x)
        return (
            len(self._stall_progress) == STALL_TICKS
            and sum(self._stall_progress) < STALL_MIN_PROGRESS_MM
        )

    def _retract(self) -> np.ndarray:
        self._target_x = max(RETRACT_TARGET_X_MM, self._target_x - RETRACT_STEP_MM)
        return np.array([self._target_x, *self._target_lateral])


def make_policy(
    method: str, depth_mm: float, *, force_threshold_n: float = FORCE_THRESHOLD_N
) -> InsertionPolicy:
    if method not in ("direct", "fixed_search", "contact_recovery"):
        raise ValueError(f"Unknown insertion policy {method!r}")
    if not isfinite(depth_mm) or depth_mm <= 0:
        raise ValueError("Insertion depth must be positive and finite.")
    if not isfinite(force_threshold_n) or force_threshold_n <= 0:
        raise ValueError("Force threshold must be positive and finite.")
    return InsertionPolicy(method, float(depth_mm), float(force_threshold_n))
