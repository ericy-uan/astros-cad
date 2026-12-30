# Astros V6 carrier board

30 December 2026, version 1. **Designed and checked in KiCad 10. Not made or tested.**

The boards we bought are soldered onto this PCB. It replaces the breadboard and most of the loose wires. It runs from one lithium cell (3.7 V). Open `astros-carrier.kicad_pro`.

| Front | Back |
|---|---|
| ![Front](front.png) | ![Back](back.png) |

[Circuit diagram](circuit-diagram.pdf)

## Checks

| Check | Result |
|---|---|
| Circuit diagram (ERC) | 0 errors, 0 warnings |
| Board rules (DRC) | 0 errors, 0 warnings |
| Missing connections | 0 |
| Board matches diagram | Yes |
| Same check with a track deleted and a part moved | 7 errors, 1 missing connection, so it does find faults |

I turned off one rule: wire holes and one screw sit under the Feather on purpose.

## What goes where

| Part | Fits |
|---|---|
| Feather RP2040, RFM95W radio, SCD-40 CO2 sensor | On the front, 1.5 mm above the PCB |
| Motion, pressure + GPS, gas, data logger | Wires to the labelled holes, from the back |
| Battery, switch, 5 V board, servo | Wires to the labelled holes at the bottom |

Small parts: Q1 AO3401A, Q2 2N7002, R1 and R2 100k, R3 330 ohm, C2 100 nF (all large enough to solder by hand), C1 470 uF 10 V, 8 x 11.5 mm, lying flat.

Outline 49.2 x 64.2 mm, 2 layers, 1.6 mm thick, three 2.7 mm holes.

## Pins

| Signal | Feather pin |
|---|---|
| SDA, SCL | SDA, SCL |
| SCK, MOSI, MISO | SCK, MO, MI |
| SD card select | D10 |
| Radio select, reset, interrupt | D9, D11, D6 |
| Servo signal | D5 |
| Servo power | D12, off until the code turns it on |

## Before ordering

1. Print the board at 100 % size and lay every real board on it. The holes come from Adafruit's board files.
2. Solder the wires **before** the Feather, because it covers their holes. Trim everything on the back to under 2 mm.
3. The gas sensor runs on 5 V. Measure its SDA and SCL with nothing else attached. They must stay at or below 3.3 V.
4. Never plug USB into the Feather and the 5 V board at the same time.
5. The CO2 board has pins on one side only. Support its other end with foam tape.
