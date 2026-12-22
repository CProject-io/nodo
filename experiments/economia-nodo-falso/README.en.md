# How much does a fake node cost?

*Condensed English version of the [Spanish report](README.md).*

**Status:** cost model with December 2026 prices from Uruguay and our own estimates. There is no network, token or reward. **Nothing here is a promise of payment.**

## Result

Cost per year, in USD, with purchases spread over the life of the equipment. The table shows the median and the central 90 % of 20,000 price combinations ([modelo.py](modelo.py)).

| Node | Cost per year |
|---|---|
| Honest and new, with a 100 W panel and battery | 89 (72–115) |
| Honest, already has solar power, buys the computer | 25 (19–33) |
| Honest, already has solar power and a computer | 9 (6–13) |
| **Fake, with a real meter and a supply that copies the light** | **20 (15–27)** |
| **Fake, software only** | **almost 0** |

1. **A fake node was cheaper than a new honest one in every combination.** It buys no panel, battery or computer.
2. **So paying per reported kWh cannot both fund a new honest node and make faking pointless.** A cautious cap is about USD 14 to 15 per node per year, and only with a meter that is hard to copy. Such a meter does not exist yet.
3. **If a node is only a key in a program, the safe cap is zero.** One computer can sign invented data for thousands of nodes.
4. **The energy itself is worth little.** Everything a 100 W panel produces in a year is worth about USD 35 at local prices.

## The larger risk

If generation decided who validates blocks, an attacker would want votes, not rewards. In a network of 100 honest nodes, 50 fakes reach one third, where many consensus systems stop being safe. We estimate that would cost about USD 4,000 with equipment and almost nothing with software.

That is why generation gives no votes in the current design.

## Limits

- **Many costs are our own estimates**, such as the battery, sealed meter, fake supply, lifetimes and maintenance. They are marked "e" in [modelo.py](modelo.py) and easy to change.
- Prices are from Uruguay. Where electricity is cheaper, faking is cheaper too.
- The model only considers money. People may run an honest node for other reasons.

Sources are listed in the [Spanish report](README.md#fuentes).
