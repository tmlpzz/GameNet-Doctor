# GameNet Doctor

A free, open-source, read-only Windows desktop tool for diagnosing gaming network issues and tracking unexpected playback activity by process.

[Português 🇧🇷](README.pt-BR.md) · [MIT license](LICENSE) · [Contributing](CONTRIBUTING.md)

**Help test or contribute:** [Manual testing guide](TESTING.md) · [Open issues](https://github.com/tmlpzz/GameNet-Doctor/issues) · [Security](SECURITY.md)

## Features — development preview

- Native IPv4 ICMP monitoring for one or two destinations, with rolling latency, average, loss, jitter and peak.
- A live chart that leaves gaps for missing replies instead of treating them as zero latency.
- Windows Core Audio session peak monitoring on the default playback device, with timestamped event history and process IDs.
- Local JSON and CSV report export (CSV on the main branch). No telemetry, account, payment or admin privileges required.

## Quick start

1. Install [Python 3.11 or 3.12 for Windows](https://www.python.org/downloads/windows/) with Tcl/Tk and the Python launcher.
2. Download or clone this repository and extract it if needed.
3. Double-click `iniciar.bat` (initial setup installs Python dependencies; internet access required).
4. Select **Rede** for network monitoring or **Áudio** for audio monitoring.

For an experimental unsigned executable, check the latest successful [Windows build](https://github.com/tmlpzz/GameNet-Doctor/actions/workflows/windows-build.yml). Artifacts expire after seven days and require signing in to GitHub. The source launcher remains the supported preview path; real desktop validation is still needed.

Or, in PowerShell from the project directory (no activation required):

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

## How to diagnose

**Network:** use an external target such as `1.1.1.1`. Run `ipconfig` to find your default gateway, then enter it as the optional second target. Start the test while playing. Spikes at both targets may indicate a local issue; spikes only on the external target may involve the upstream path. These are clues, not proof.

The chart and cards retain the latest 120 samples per target; cards refer to the primary target. Jitter is the mean absolute difference between consecutive successful RTT samples. Loss is the share of completed ICMP attempts without a successful response; local measurement errors are excluded. ICMP can be filtered or rate-limited and is not the game's UDP latency.

**Audio:** start monitoring before an unexpected sound occurs. Compare its time with the event list. The tool samples playback peaks roughly every 100 ms and refreshes sessions about once a second. A peak of at least 2% triggers a process event; three quiet samples separate bursts. It measures amplitude, not perceived loudness, and does not capture audio content. Brief sounds may be missed, and browser audio may be attributed to the browser rather than a tab. Only the default playback endpoint is monitored. A missing meter or session cannot prove silence.

**Report export:** JSON includes summary metrics; CSV on the main branch contains retained raw network samples and audio events in a single table. Missing latency remains blank, not zero. Audio peak percentage is amplitude, not perceived loudness. CSV text that could be interpreted as spreadsheet formulas is escaped.

## Privacy and safety

Monitoring starts only when you click Start. ICMP probes are sent to the selected targets. Audio readings remain local. Export is opt-in and may include destination IP addresses and process names/PIDs; review reports before posting. The app does not change drivers, adapters, firewall rules, registry settings, or security controls. It does not inject into games.

## Development

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Windows-specific smoke tests include IPv4 loopback and Core Audio dependency imports. The actual Windows GUI and live audio capture require manual validation. Version 0.1.0 has no signed binary or installer yet; use the source launcher.

### Roadmap

- [ ] Validate Windows 10/11 on physical hardware
- [ ] Support multiple playback devices and English UI
- [ ] Add automatic gateway detection
- [ ] Validate the experimental Windows package before publishing a portable release

Useful API references: [Microsoft ICMP](https://learn.microsoft.com/en-us/windows/win32/api/icmpapi/nf-icmpapi-icmpsendecho), [pycaw](https://github.com/AndreMiras/pycaw). GameNet Doctor is not affiliated with Valve, FACEIT, Microsoft or any game.
