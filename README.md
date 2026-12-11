# everHome for Home Assistant

Brings the shutters, blinds, curtains, awnings and garage doors of an
[everHome](https://everhome.cloud) CloudBox into Home Assistant as normal covers.
Useful for radio motors (e.g. 433/868 MHz) that only everHome can talk to.

> Unofficial. Not made by or affiliated with everHome.

## How it works

Home Assistant talks to the everHome cloud (there is no local API on the CloudBox).
It lists your devices every 30 seconds and sends the device's own actions
(for example `up`, `down`, `stop`). Login uses everHome's OAuth2, and the token
is renewed automatically.

Radio motors usually do not report their position. Then Home Assistant remembers
the last command and shows both arrows as usable.

## Setup

1. Log in at <https://everhome.cloud/de/entwickler/anwendungen> and create an
   application. Keep the **Client ID** and **Client Secret** (the secret is shown once).
   If asked for a redirect URL, use `https://my.home-assistant.io/redirect/oauth`.
2. Add this repository as a custom repository (category *Integration*) and install **everHome**.
3. Restart Home Assistant.
4. *Settings → Devices & services → Add integration → everHome*. Enter Client ID and
   Client Secret, then allow access on the everHome page.

## Attributes

Each cover shows `everhome_actions` and `everhome_states`: what everHome offers
for that device. Handy if a button does not work. Please open an issue with them
(remove anything personal).

## Development

```bash
python3 -m unittest discover tests
```
