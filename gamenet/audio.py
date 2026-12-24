"""Read-only peak sampling of default Windows playback device."""
import time
from .core import AudioEvents, now

def monitor(stop, publish):
    # The caller starts a dedicated thread. All COM operations stay on it.
    try:
        import comtypes
        from pycaw.pycaw import AudioUtilities
        from pycaw.api.endpointvolume import IAudioMeterInformation
    except ImportError as exc:
        publish({}, [], "dependency: " + str(exc))
        return
    tracker = AudioEvents()
    initialized = False
    try:
        comtypes.CoInitialize()
        initialized = True
        meters = []
        refresh = 0.0
        last_publish = 0.0
        while not stop.is_set():
            t = time.monotonic()
            if t >= refresh:
                meters = []
                try:
                    sessions = AudioUtilities.GetAllSessions()
                    for session in sessions:
                        try:
                            pid = session.ProcessId
                            process = session.Process
                            name = process.name() if process else ("System sounds" if not pid else f"PID {pid}")
                            meter = session._ctl.QueryInterface(IAudioMeterInformation)
                            meters.append((session, pid, name, meter))
                        except Exception:
                            continue
                    refresh = t + 1.0
                    error = "" if not sessions or meters else "No readable audio meters"
                except Exception as exc:
                    error = str(exc)
                    refresh = t + 1.0
            readings = {}
            for _, pid, name, meter in meters:
                try:
                    peak = max(0.0, min(1.0, float(meter.GetPeakValue())))
                    if pid not in readings or readings[pid][1] < peak:
                        readings[pid] = (name, peak)
                except Exception:
                    continue
            tracker.update(readings, now())
            if t - last_publish >= .25:
                publish(readings, [dict(event) for event in tracker.events], error)
                last_publish = t
            stop.wait(.10)
    except Exception as exc:
        publish({}, [dict(event) for event in tracker.events], str(exc))
    finally:
        if initialized:
            meters = []
            sessions = []
            comtypes.CoUninitialize()
