# Minimal network: four virtual nodes

*[Versión en español](README.md)*

**Status:** works as a simulation on a single computer. No radios, devices or energy are involved.

## The question

> If the node carrying the messages goes down, does the network find another path on its own?

```text
        B (relay)
       /         \
  A --+           +-- D
       \         /
        C (relay)
```

A and D have no direct connection. Each node is a separate program running [Reticulum](https://github.com/markqvist/Reticulum), an encrypted networking stack that can also run over LoRa radio and WiFi.

## Result

| Stage | What happened |
|---|---|
| 1. Everything on | D confirmed 20 of 20 messages. The text cannot be read in the traffic seen by the relay |
| 2. The relay in use goes down | 20 of 20. The network switched to the other relay in 3 to 5 seconds |
| 3. Both relays are down | The message is not reported as delivered |
| 4. One relay returns, with no memory | 5 of 5. The first message took between 0.2 and 14 seconds |

The final version passed all 8 runs we made. A message counts as delivered only when D confirms it with its signature.

## What we learned

1. **Nodes must announce themselves from time to time.** In an earlier version without periodic announcements, stage 4 failed in 1 of 3 runs. It appears that A asked for D before D had reconnected.
2. **A relay needs `gateway` mode** to look for paths it does not know.
3. **Joining the network costs energy.** To limit spam, Reticulum requires a computation for each new identity. Its default needs about 33 million attempts on average, which we estimate at about a minute on our test PC. It is done once and stored, but a small device could take much longer. It is disabled here.

## What this does not test

- Radio range, interference or speed. The times come from one computer.
- Many nodes, dishonest nodes or attacks.
- Censorship resistance or energy autonomy.
- Anything about a blockchain.

## Run it

```bash
pip install -r requirements.txt
python red_minima.py
```

It takes less than a minute and prints in Spanish: `BIEN` means pass, `MAL` means fail, and the last line is `todo bien` (all good) or the number of failures (`fallas`). Tested only on Windows with Python 3.12.

## Reticulum's license

This test program is MIT, like the rest of the repository. Reticulum has its own license: it can be used, modified and sold, but not in systems meant to harm people or to create AI training datasets. Because of those restrictions it does not fit the usual definition of open source. We have to decide whether that is acceptable before building on it.
