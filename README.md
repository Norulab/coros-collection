<a href="https://norulab.com/en/watch-faces/#atelier-15"><img src="https://norulab.com/assets/portfolio/norulab-studio.png" width="56" height="56" alt="Norulab"></a>

# Norulab • COROS PACE Pro

[简体中文安装指南](README.zh-CN.md) · [Français](README.fr.md) · [Español](README.es.md) · [Català](README.ca.md)

Five free, editable [CorosLink](https://github.com/JunAkerBuilds/CorosLink) projects. Choose a ZIP below and import it as a watchface project in CorosLink. Select **PACE Pro** and verify the preview before transferring. These are community projects, not watch firmware or official COROS Store listings. Hardware transfer and display are unverified.

![Active and always-on previews decoded from compiled files](preview.png)

[Installation guide and downloads](https://norulab.com/en/watch-faces/#atelier-coros) · [Français](https://norulab.com/fr/cadrans/#atelier-coros) · [Español](https://norulab.com/es/esferas/#atelier-coros) · [Català](https://norulab.com/ca/esferes/#atelier-coros)

The active screen shows 24-hour time and month-day. The always-on view keeps the clock on a black field. Only numbers update.

* [Quai 08](https://github.com/Norulab/coros-collection/releases/download/v1.0.0/quai-08-PACE-Pro.zip)
* [Balise](https://github.com/Norulab/coros-collection/releases/download/v1.0.0/balise-PACE-Pro.zip)
* [Magnétique](https://github.com/Norulab/coros-collection/releases/download/v1.0.0/magnetique-PACE-Pro.zip)
* [Motel 59](https://github.com/Norulab/coros-collection/releases/download/v1.0.0/motel-59-PACE-Pro.zip)
* [Ligne de fuite](https://github.com/Norulab/coros-collection/releases/download/v1.0.0/ligne-de-fuite-PACE-Pro.zip)

[Rivage · Crique Azur on CorosLink](https://watchfaces.coroslink.com/face/rivage-crique-azur-2b96202c-bf3e-4cab-b775-dcab29774b59)

## Rebuild and test

Install Python 3, Pillow, Node and npm. Check out [CorosLink at cfadafa](https://github.com/JunAkerBuilds/CorosLink/tree/cfadafa5e3da80b122008eeb141528077f994778) and run `npm ci --ignore-scripts`, `node node_modules/electron/install.js`, then `npm run build:electron` in that checkout. Download the [PACE Pro SIMPLE reference](https://s3.coros.com/watchface_template/202609/1789710652UZBM120MSS6MZC6RQ7AC.zip) as SIMPLE.zip. From this directory run:

```sh
COROSLINK=/path/to/CorosLink TEMPLATE=/path/to/SIMPLE.zip sh build.sh
```

The build verifies the template hash. It uses the official template identifiers and language keys alongside original artwork, glyphs and layouts. It exports both 416 and 800 pixel resolutions, reopens each archive, checks the DAT and preview hashes and compiles locally. The verifier decodes the compiled bitmap blocks and tests the displayed time, midnight, leap-day date changes, layout bounds and always-on pixel coverage.

Norulab code and drawings are under the MIT license. External tools and templates retain their own terms. [More watchfaces](https://norulab.com/en/watch-faces/).

## More from Norulab

[Explore the Atelier collection](https://norulab.com/en/watch-faces/#atelier-15) or [ask about a custom design for a sports watch](https://norulab.com/en/watch-faces/#watch-face-licensing).

**Free Garmin editions** · [Quai 08](https://norulab.com/en/watch-faces/garmin-collection/quai-08/) · [Balise](https://norulab.com/en/watch-faces/garmin-collection/balise/) · [Magnétique](https://norulab.com/garmin-watch-faces/magnetique/) · [Motel 59](https://norulab.com/garmin-watch-faces/motel-59/) · [Ligne de fuite](https://norulab.com/garmin-watch-faces/ligne-de-fuite/)

[Compare ten paid Garmin designs and see prices for France and Spain](https://norulab.com/en/watch-faces/#atelier-garmin) · [Check compatibility by watch model](https://norulab.com/en/watch-faces/garmin-collection/#finder)

**Wear OS 4+** · [Papier, a separate paid watch face](https://norulab.com/en/watch-faces/papier-wear-os/) · [Explore the Wear OS collection](https://norulab.com/en/watch-faces/wear-os/)
