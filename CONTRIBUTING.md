# How to help

C-Project is at the research stage. No node hardware or node software exists yet, so the most useful help right now is **checking whether our ideas survive contact with reality**. Finding a mistake counts as a contribution.

Start with the [experiments overview](experiments/README.md). The simulations run on any computer in under two minutes.

## Where help is needed

| Task | You need | Done when |
|---|---|---|
| [**1. Review the circuit**](https://github.com/CProject-io/nodo/issues/8) before anyone builds it | Electronics experience | Problems are listed, or the [circuit](experiments/validador-curva-iv/README.en.md#how-it-works) is confirmed as safe and sensible |
| [**2. Measure a real panel**](https://github.com/CProject-io/nodo/issues/9) | About USD 40–90 in parts, basic electronics and sun | 100 curves are shared as CSV files, with the panel model and sky conditions |
| [**3. Catch the diode string**](https://github.com/CProject-io/nodo/issues/10) | Python, or knowledge of solar cells | A simulated signal separates case A4 from a real panel, or there is a clear argument that cheap sensors cannot do it |
| [**4. Use real clouds**](https://github.com/CProject-io/nodo/issues/11) | Python and a public irradiance dataset | The [second-signal simulation](experiments/validador-curva-iv/SECOND_SIGNAL.en.md) runs on measured data instead of invented clouds |
| [**5. Add the light reference to the firmware**](https://github.com/CProject-io/nodo/issues/12) | ESP32 and Arduino | A second INA226 at address 0x41 is read just before and after each sweep |
| [**6. Check the cost model**](https://github.com/CProject-io/nodo/issues/13) | Local prices from your country | The [estimates](experiments/economia-nodo-falso/README.en.md) are replaced with sourced prices |
| [**7. Question the blockchain**](https://github.com/CProject-io/nodo/issues/14) | Distributed systems experience | There is a reasoned comparison with a simpler shared ledger |
| [**8. Translate the program output to English**](https://github.com/CProject-io/nodo/issues/15) | Basic Python | The four simulations print in English. Good first task |
| **9. Run the network test on Linux or macOS** | Python | The [four-node test](experiments/red-minima/README.en.md) passes there, or its failure is described. Good first task |

If you build the circuit, read the [safety notes](experiments/validador-curva-iv/README.en.md#safety) first.

## How to take part

1. Comment on the task you want to work on, or suggest something else in [Discussions](https://github.com/orgs/CProject-io/discussions). English and Spanish are both fine.
2. Fork the repository and open a pull request. Small ones are easier to review.
3. Say what you measured, what you simulated and what you estimated. Publish results that go against the idea too.

Contributions are voluntary and unpaid. They do not create a right to tokens, payment or a share in the project; see the [general guide](https://github.com/CProject-io/LandingDocs/blob/main/CONTRIBUTING.md). We are not accepting donations or investment. Contributions are released under the [MIT License](LICENSE).
