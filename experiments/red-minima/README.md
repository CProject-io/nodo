# Red mínima: cuatro nodos virtuales

*[English version](README.en.md)*

**Estado:** funciona como simulación en una sola computadora. No hay radios, equipos ni energía de por medio.

## Qué queremos averiguar

> Si se apaga el nodo que lleva los mensajes, ¿la red encuentra sola otro camino?

```text
        B (repetidor)
       /             \
  A --+               +-- D
       \             /
        C (repetidor)
```

A y D no están conectados entre sí. Cada nodo es un programa aparte y usa [Reticulum](https://github.com/markqvist/Reticulum), una red cifrada que también funciona sobre radio LoRa y WiFi.

## Resultado

| Etapa | Qué pasó |
|---|---|
| 1. Todo encendido | D confirmó 20 de 20 mensajes. En lo que pasó por el repetidor no se lee el texto |
| 2. Se apaga el repetidor en uso | 20 de 20. La red cambió al otro repetidor en 3 a 5 segundos |
| 3. Se apagan los dos | El mensaje no se da por entregado |
| 4. Vuelve un repetidor, sin memoria | 5 de 5. El primero tardó entre 0,2 y 14 segundos |

La versión final pasó las 8 corridas que hicimos. Un mensaje cuenta como entregado solo si D lo confirma con su firma.

## Qué aprendimos

1. **Los nodos tienen que anunciarse cada tanto.** En una versión anterior, sin anuncios periódicos, la etapa 4 falló en 1 de 3 corridas. Parece que A preguntaba por D antes de que D se reconectara.
2. **Un repetidor necesita el modo `gateway`** para buscar caminos que no conoce.
3. **Entrar a la red cuesta energía.** Contra el spam, Reticulum pide un cálculo por cada identidad nueva. Con su valor por defecto son unos 33 millones de intentos en promedio, que estimamos en alrededor de un minuto en la PC de prueba. Se hace una vez y se guarda, pero en un equipo chico puede ser mucho más. Acá está desactivado.

## Lo que no prueba

- Alcance, interferencias o velocidad de una radio. Los tiempos son de una computadora.
- Muchos nodos, nodos que mienten o ataques.
- Resistencia a la censura o autonomía de energía.
- Nada sobre blockchain.

## Cómo correrlo

```bash
pip install -r requirements.txt
python red_minima.py
```

Tarda menos de un minuto. Termina con `todo bien` o con la cantidad de fallas. Probado solo en Windows con Python 3.12.

## Licencia de Reticulum

El programa de prueba es MIT, como el resto del repositorio. Reticulum tiene una licencia propia: permite usarlo, modificarlo y venderlo, pero prohíbe usarlo en sistemas hechos para dañar personas y para crear datos de entrenamiento de IA. Por esas restricciones no encaja en la definición habitual de código abierto. Hay que decidir si es aceptable antes de construir sobre él.
