# Interview preparation: DDoS Detection Simulator

A study guide for explaining this project. Keep the code open next to it and find every part that is mentioned.

## 1. What problem does it solve?

Blocking fast addresses stops a simple flood, but not one that comes from hundreds of slow machines. This project shows the difference with numbers.

## 2. Why did I build it?

Write this answer in your own words, because an interviewer will notice a memorized one. Two honest starting points: what did you expect before you ran the distributed scenario, and what happened?

## 3. How does the architecture work?

`simulate.py` creates request records in memory. `detect.py` runs two detectors and compares them with the true answer. `chart.py` draws the result. No network connection is opened.

## 4. Important components

- **`simulate.py`** Scenarios and random arrival times.
- **`detect.py`** Both detectors and the scoring.
- **`chart.py`** SVG charts.
- **`cli.py`** Options and the result table.

## 5. Important functions

- **`_arrivals()`** Creates realistic random times, known as a Poisson process.
- **`generate()`** Mixes normal visitors, bots and crowds.
- **`detect()`** Per-address limit and total-traffic alarm.
- **`score()`** Counts caught attackers, wrongly blocked visitors and the delay.

## 6. Detection logic

Rule 1 blocks an address that sends more than 50 requests in 5 seconds. Rule 2 raises an alarm when total traffic in one second is more than 4 times the learned level.

## 7. Technologies and reasons

- **Simulation:** Safe and repeatable, and the true answer is known.
- **Fixed random seed:** Everybody gets the same result.
- **SVG:** A chart is just text, so no library is needed.

## 8. Which security problems does it address?

It is about availability: request floods from one or many sources.

## 9. Limitations

- Real traffic is less regular
- The detectors were tuned on these scenarios
- The alarm shows a flood but not the attackers
- After a lasting rise in real traffic, the alarm never stops

## 10. What would I improve next?

Show missed attacks and false alarms for many limits, to make the trade-off visible.

## 11. Ten interview questions

**1. DoS or DDoS?**

DoS comes from one source. DDoS comes from many sources at once.

**2. Why does the per-address limit miss the distributed flood?**

Each of the 400 bots sends about 2 requests per second, which is less than the limit.

**3. How do real companies handle DDoS?**

Content networks and scrubbing services absorb traffic, together with caching, rate limits and challenges.

**4. How is a crowd different from an attack?**

Real visitors arrive gradually, load whole pages and move around. Rate alone cannot always tell.

**5. What is a false positive here?**

A real visitor who is blocked, or an alarm without an attack.

**6. Why freeze the normal level during an alarm?**

Otherwise a long attack would become normal. The price is that a real, lasting rise keeps the alarm on.

**7. Why not send real traffic?**

It could harm systems, and it is not needed to study detection.

**8. What does the seed do?**

It makes the random numbers repeatable, so a result can be checked by others.

**9. How reliable are the results?**

Thirty different seeds gave the same picture, but it is still simulated traffic that the detectors were tuned on.

**10. What did changing the factor to 1.5 show?**

The crowd of real visitors caused 59 seconds of false alarms. A sensitive limit has a price.

## 12. Five changes to make yourself

1. Add a scenario in which the flood grows slowly, and see whether it is found.
2. Make the frozen level recover after five minutes, and explain the new risk.
3. Plot false alarms for ten different factors.
4. Add a list of trusted addresses.
5. Combine addresses into /24 networks and measure whether that helps.

Commit each change yourself, with a message that says what you changed and why.
