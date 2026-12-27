# Experiments

C-Project wants a network in which every member is a node that runs on its own renewable energy, so that it is harder to censor or shut down. These experiments ask two things: can the nodes keep communicating, and can we check that their energy is their own?

> **Everything here is simulation, estimates or desk research.** No circuit has been built, no panel has been measured and no customer has been interviewed. The next step is to test it on real hardware, and [we need help](../CONTRIBUTING.md).

## What we found so far

| Question | Current answer | Details |
|---|---|---|
| Can a cheap meter tell a solar panel from a power supply? | Simple fakes, yes. A current source with a string of diodes passed 98 % of the time in simulation, about the same as a real panel. | [English](validador-curva-iv/README.en.md) · [Spanish design](validador-curva-iv/DISENO.md) and [guide](validador-curva-iv/README.md) |
| Does comparing it with nearby sunlight fix that? | Only partly. It needs an independent light sensor within about 50 to 200 m, and it fails if the attacker copies the local light in real time. | [English](validador-curva-iv/SECOND_SIGNAL.en.md) · [Spanish](validador-curva-iv/SEGUNDA_SENAL.md) |
| Can a reward cap make faking pointless? | Not while also paying for a new honest node. We estimate about USD 89 a year for an honest node and USD 20 for a fake one. | [English](economia-nodo-falso/README.en.md) · [Spanish](economia-nodo-falso/README.md) |
| Could a paid service help cover the costs? This is a side question, not the purpose of the network. | Remote monitoring of livestock water is our best candidate, with thin margins and existing competitors. | [English](demanda-servicios/README.en.md) · [Spanish](demanda-servicios/README.md) |
| Can nodes keep talking when one of them goes down? | Yes, with four virtual nodes on one computer: messages stay encrypted and switch to another relay in 3 to 5 seconds. No radios yet. | [English](red-minima/README.en.md) · [Spanish](red-minima/README.md) |

**What changed because of this:** generated energy no longer decides who validates blocks or who votes. Reported energy earns no reward for now, and how the network would cover its costs is still open. See [Proof of Generation](https://github.com/CProject-io/LandingDocs/blob/main/%F0%9F%93%81%20docs/PoG.md).

## Run the simulations

You need Python 3 and no hardware. From this folder:

```bash
pip install -r requirements.txt
python validador-curva-iv/simulacion.py
python validador-curva-iv/simulacion_segunda_senal.py
python economia-nodo-falso/modelo.py
python demanda-servicios/modelo.py
```

The first two take about half a minute each. The programs print in Spanish:

| Spanish | English |
|---|---|
| umbral | threshold |
| aceptadas | accepted as a real panel |
| sombra | shade |
| cadena de diodos | diode string |
| fuente fija | fixed supply |
| copia la luz, 1 s tarde | copies the light, 1 s late |
| nodo honesto / falso | honest / fake node |
| gana en | is profitable in |

The network test is separate because it installs [Reticulum](https://github.com/markqvist/Reticulum), which has [its own license](red-minima/README.en.md#reticulums-license):

```bash
pip install -r red-minima/requirements.txt
python red-minima/red_minima.py
```

## How we worked

C-Project's maintainers used an AI assistant (Claude) to design these experiments, write the code and draft the reports. Treat the results as proposals to check, not as expert-reviewed work. Corrections are welcome, especially from people who have measured real panels.
