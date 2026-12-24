"""Platform-independent measurement and event logic."""
from dataclasses import dataclass
from statistics import mean
from collections import deque
from datetime import datetime

@dataclass(frozen=True)
class Sample:
    timestamp: str
    status: str
    ms: float | None = None
    detail: str = ""

def now():
    return datetime.now().astimezone().isoformat(timespec="milliseconds")

def summarize(samples):
    valid = [s.ms for s in samples if s.status == "ok" and s.ms is not None]
    sent = sum(s.status in ("ok", "timeout", "unreachable") for s in samples)
    pairs = [(a.ms, b.ms) for a, b in zip(samples, samples[1:])
             if a.status == b.status == "ok" and a.ms is not None and b.ms is not None]
    return {
        "latest": samples[-1].ms if samples and samples[-1].status == "ok" else None,
        "mean": mean(valid) if valid else None,
        "max": max(valid) if valid else None,
        "loss": 100 * (sent - len(valid)) / sent if sent else None,
        "jitter": mean(abs(a-b) for a,b in pairs) if pairs else None,
        "count": sent,
    }

class AudioEvents:
    """Detect new audible bursts by PID. Three quiet samples separate bursts."""
    def __init__(self, threshold=0.02, capacity=1000):
        self.threshold = threshold
        self.events = deque(maxlen=capacity)
        self.active = {}

    def update(self, readings, timestamp):
        # PID -> (display name, peak). Missing sessions count as quiet.
        for pid, (name, peak) in readings.items():
            if peak >= self.threshold:
                if pid not in self.active:
                    event = {"time": timestamp, "pid": pid, "process": name, "peak": peak}
                    self.events.append(event)
                    self.active[pid] = [0, event]
                else:
                    state = self.active[pid]
                    state[0] = 0
                    state[1]["peak"] = max(peak, state[1]["peak"])
        for pid in list(self.active):
            if pid not in readings or readings[pid][1] < self.threshold:
                self.active[pid][0] += 1
                if self.active[pid][0] >= 3:
                    del self.active[pid]
