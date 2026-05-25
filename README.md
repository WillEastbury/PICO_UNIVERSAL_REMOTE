# PICO_UNIVERSAL_REMOTE

A phone-first web remote for controlling a Hisense TV over infrared with a Raspberry Pi Pico 2 W and a Grove IR transmitter.

The deployed system is:

```text
Phone browser -> Google SSO -> FastAPI server -> Pico HTTP poller -> Grove IR TX -> TV
```

The project started from Seeed's Arduino IR reference library and now contains a MicroPython IR transmitter, a FastAPI control server, an AKS deployment, and a live-captured Hisense 85A6NTUK command table.

## What we built

- Created a Pico-based IR remote service with a browser UI and Google sign-in.
- Pulled `Seeed-Studio/Seeed_Arduino_IR` into `sources_upstream/` as protocol reference material.
- Ported NEC, NEC-extended, RC5, and Sony SIRC senders to MicroPython.
- Tuned the Grove IR transmitter on Pico GP26/A0 to 50% duty for reliable TV reception.
- Added a Pico polling client that fetches queued commands from the server and acknowledges transmission.
- Worked around MicroPython RP2350 DNS issues by adding a raw UDP DNS resolver and optional static `SERVER_IP`.
- Built a FastAPI server with Google OAuth for users and a static bearer token for the Pico.
- Deployed the server to AKS behind `https://homeremote.wavefunctionlabs.com`.
- Captured the original Hisense remote with a Grove IR receiver on GP27/A1 and replaced guessed codes with verified NECx codes.
- Added a reusable labelled capture tool at `pico/scripts/ircapture_labelled.py`.
- Reworked the web UI into a phone-first layout that uses screen width efficiently and avoids the non-rendering power glyph.
- Removed the non-working Spotify button and added experimental ITVX/iPlayer direct-launch candidates for testing.

## Hardware

| Part | Purpose |
|---|---|
| Raspberry Pi Pico 2 W | WiFi-connected MicroPython IR bridge |
| Grove Shield for Pi Pico | Simple Grove connector breakout |
| Grove Infrared Transmitter v1.2 | IR output, connected to A0 / GP26 |
| Grove Infrared Receiver | Optional capture/debug tool, connected to A1 / GP27 |

## Project layout

```text
PICO_UNIVERSAL_REMOTE/
|-- k8s/                    AKS manifests and Kaniko build job
|-- pico/                   MicroPython code copied to the Pico
|   |-- ir/                 IR transmitter + protocol encoders
|   |-- scripts/            Capture/learning utilities
|   |-- client.py           Polls server and transmits commands
|   |-- main.py             WiFi connect + resilient poll loop
|   `-- wifi_config.example.py
|-- server/                 FastAPI app and static web remote
|   |-- hisense_codes.py    Live-captured Hisense command table
|   |-- server.py           API, OAuth, queue, status
|   `-- static/index.html   Phone-first remote UI
`-- sources_upstream/       Seeed Arduino IR reference library
```

## Captured Hisense protocol

The Hisense 85A6NTUK remote captured in this project uses NEC-extended (NECx), not the older common Hisense NEC1 address.

- Main address: `0xBF00`
- Secondary app-launch address: `0xBA00`
- Frame format: `addr_low | addr_high | command | ~command`
- Carrier: 38 kHz

Notable captured buttons:

| Button | Address | Command |
|---|---:|---:|
| Power | `0xBF00` | `0x0D` |
| Source | `0xBF00` | `0x12` |
| Netflix | `0xBF00` | `0x2D` |
| Prime Video | `0xBF00` | `0xBB` |
| Disney+ | `0xBF00` | `0x6A` |
| YouTube | `0xBF00` | `0xAA` |
| VIDAA | `0xBA00` | `0x49` |
| NOW | `0xBA00` | `0x0F` |
| Freely | `0xBA00` | `0x4F` |
| KID | `0xBA00` | `0x25` |
| iPlayer | `0xBA00` | `0x1D` experimental |
| ITVX | `0xBA00` | `0x1F` experimental |
| Rakuten | `0xBF00` | `0xD9` |
| Voice | `0xBF00` | `0xD5` |
| Subtitle | `0xBF00` | `0x1F` |

All commands are defined in `server/hisense_codes.py`. ITVX and iPlayer were not present on the original remote, so their entries are unverified VIDAA app-hotkey candidates rather than captured codes.

## Server setup

Create server secrets from the example file:

```powershell
cd server
Copy-Item .env.example .env
```

Fill in:

- `GOOGLE_CLIENT_ID`
- `GOOGLE_CLIENT_SECRET`
- `SECRET_KEY`
- `PICO_DEVICE_TOKEN`

Run locally:

```powershell
cd server
python -m pip install -r requirements.txt
python -m uvicorn server:app --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000`.

## Pico setup

Install MicroPython for Raspberry Pi Pico 2 W, then create a local config file:

```powershell
Copy-Item pico\wifi_config.example.py pico\wifi_config.py
```

Edit `pico\wifi_config.py` with WiFi settings, `SERVER_URL`, optional `SERVER_IP`, and the same `PICO_DEVICE_TOKEN` used by the server.

Copy firmware to the Pico:

```powershell
mpremote mkdir :ir
mpremote cp pico\main.py :main.py
mpremote cp pico\client.py :client.py
mpremote cp pico\wifi_config.py :wifi_config.py
mpremote cp pico\ir\__init__.py :ir\__init__.py
mpremote cp pico\ir\ir_tx.py :ir\ir_tx.py
mpremote cp pico\ir\nec.py :ir\nec.py
mpremote cp pico\ir\rc5.py :ir\rc5.py
mpremote cp pico\ir\sony.py :ir\sony.py
mpremote reset
```

`pico/wifi_config.py` is intentionally ignored by Git because it contains local WiFi credentials and the Pico device token.

## Capturing more buttons

Connect a Grove IR receiver to A1 / GP27, place the original remote 10-30 cm from the receiver, then run:

```powershell
mpremote run pico\scripts\ircapture_labelled.py
```

The script prints `PRESS <button>` prompts and emits decoded NEC/NECx lines such as:

```text
GOT netflix NECX addr=0xBF00 cmd=0x2D
```

Update `server/hisense_codes.py` with any newly captured command.

## AKS deployment

The included manifests deploy the FastAPI server to the `ir-remote` namespace. The checked-in secret manifest is a placeholder; apply real secrets separately.

Build and roll out:

```powershell
kubectl delete job kaniko-build -n ir-remote --ignore-not-found
kubectl apply -f k8s\kaniko-build-job.yaml
kubectl wait --for=condition=Complete job/kaniko-build -n ir-remote --timeout=240s
kubectl rollout restart deployment/ir-remote-server -n ir-remote
kubectl rollout status deployment/ir-remote-server -n ir-remote --timeout=180s
```

Health check:

```powershell
curl https://homeremote.wavefunctionlabs.com/healthz
```

Expected response:

```json
{"ok":true}
```

## Notes

- `sources_upstream/` is reference-only and is not deployed.
- The server records an ACK when the Pico transmits; it cannot prove the TV received the IR burst.
- The web UI posts named button commands to `/api/command/button/{name}`.
- The Pico polls `/api/next-command` and ACKs `/api/ack/{id}`.
- The labelled capture script is deliberately ASCII-only so it works cleanly through `mpremote` on Windows.
