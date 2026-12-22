# Who would pay for a node's services?

*Condensed English version of the [Spanish report](README.md).*

**Status:** desk research about Uruguay, December 2026. We have not interviewed any farmer, and nothing has been built or sold. **Nothing here is a promise of income.**

## Result

If energy cannot fund the network, someone has to pay for a service. A new node costs about USD 89 a year ([estimate](../economia-nodo-falso/README.en.md)).

| Service | What is paid today, per year | Problem |
|---|---|---|
| Storing 1 TB | USD 16 to the disk owner on Storj | Does not cover the node, even with a full disk |
| Computation | An ordinary server starts at EUR 66 | It is more reliable than a small computer at home |
| Open sensor network | About USD 2 of real use per device on Helium IoT, from secondary sources | Many devices, few customers |
| **Remote monitoring of livestock water** | USD 150 per device from a local company, plus the equipment | Thin margins and existing competitors |

Livestock water is our best candidate. A solar node with long-range radio can cover places without mobile signal, and the customer can see for themselves whether the alert arrived.

At USD 150 per measured point per year, our estimated result per farm is:

| Measured points | Result per year |
|---|---|
| 1 | USD -173 |
| 3 | USD 45 |
| 5 | USD 263 |

This includes the node, sensors, visits and support. It leaves out sales, taxes, insurance and product development. Support and travel cost more than the node.

## What it means

- The first income would be an ordinary fee, not a token.
- **One farm does not need a blockchain.** It might help when one person's node serves another person's sensors, and we still have to show that it beats an ordinary shared ledger.
- The next step is to talk to 10 farmers before building a product.

Almost all costs are our own estimates; see [modelo.py](modelo.py). Sources and company links are in the [Spanish report](README.md#fuentes).
