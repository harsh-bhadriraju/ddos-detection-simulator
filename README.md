# DDoS Detection Simulator

![CI](https://github.com/harsh-bhadriraju/ddos-detection-simulator/actions/workflows/ci.yml/badge.svg)

**Category:** Network Security / Threat Detection

Simulates normal visitors and request floods in memory, runs two rate-based detectors and scores them against the true answer. **It never sends network traffic.**

## Problem

Blocking fast addresses stops a simple flood, but not one spread over hundreds of slow machines. This project shows why, with numbers.

## Objectives

- Compare per-address and total-traffic detection
- Measure missed attackers, false blocks and delay
- Do this safely, without generating real traffic

## Key features

- Four scenarios: normal, flood, distributed flood and a crowd of real visitors
- Sliding-window limit per address
- Total-traffic alarm against a learned level
- Scoring against the true answer
- SVG charts made without extra libraries
- Repeatable results through a seed

## Technologies

Python 3.10 or newer, standard library only. Checked with `unittest`, Ruff and GitHub Actions.

## Architecture

```mermaid
flowchart LR
  A[Scenario] --> B[In-memory request records]
  B --> C[Per-address limit]
  B --> D[Total-traffic alarm]
  C --> E[Score against true answer]
  D --> E
  E --> F[Table and SVG charts]
```

## Installation

```
git clone https://github.com/harsh-bhadriraju/ddos-detection-simulator.git
cd ddos-detection-simulator
python -m venv .venv
source .venv/bin/activate
pip install .
```

On Windows, activate with `.venv\Scripts\activate`.

## Usage

```
ddossim
ddossim distributed --charts charts
ddossim crowd --factor 1.5
```

### Charts

![Distributed flood](docs/distributed.svg)

![Crowd of real visitors](docs/crowd.svg)

## Sample output

The per-address limit blocks all 5 fast attackers but none of the 400 slow ones. The total-traffic alarm catches both floods:

```
SCENARIO      REQUESTS     BLOCKED  WRONGLY    ALARM  FALSE ALARM
normal           2,469         0/0        0     none           0s
flood           11,476         5/5        0       0s           0s
distributed     26,591       0/400        0       0s           0s
crowd            5,150         0/0        0     none           0s

BLOCKED: attacking addresses blocked by the per-address limit.
ALARM: seconds from the start of the attack to the first total-traffic alarm.
```

## Security considerations

- The code opens no network connections.
- Simulated addresses come from ranges reserved for documentation and testing.

## Known limitations

- Simulated traffic is simpler than real traffic
- The detectors were tuned on these scenarios, so real results will be worse
- If real traffic permanently rises above the alarm level, the alarm never ends, because the normal level is frozen during an alarm
- The total-traffic alarm shows that a flood is happening, but not who is responsible
- With a low `--factor`, a crowd of real visitors also raises the alarm. At 1.5, the crowd scenario gives 59 seconds of false alarms

## Future improvements

- Show the trade-off between missed attacks and false alarms across many settings
- Add slow attacks that hold connections open

## Tests

```
python -m unittest discover tests
```

## Interview preparation

A beginner-friendly explanation of the code is in [INTERVIEW_PREPARATION.md](INTERVIEW_PREPARATION.md).

## Ethical and legal notice

For education, defense and authorized testing only. Use it only on systems, networks and data that
you own or have written permission to test. Unauthorized testing can be illegal.

## License

[MIT](LICENSE)
