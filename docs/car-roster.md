# Spec Builds car roster

This review covers the 15 built-in LibreCorsa cars. Four original LibreCorsa models are included alongside eight Speed Dreams conversions. The two Formula cars use LibreCorsa’s synthesized V6. The Mercedes and LC-LMDH each use a dedicated Spec Builds V8 sound bank with cockpit, exterior, throttle and overrun layers.

| Available car | Model permissions |
| --- | --- |
| LC26 Prototype | Qvist Designs body and DeX steering wheel, CC BY 4.0. |
| LC25 Prototype | shunqi body and DeX steering wheel, CC BY 4.0. |
| Mercedes-AMG GT3 Evo | Vecarz model, with toddeppe and VTX paint adaptations. The port and its images are CC BY-NC-SA 4.0. The site uses them in its noncommercial edition. |
| LC-LMDH | kilianhoffmann13’s Porsche 963, stripped and repainted by LibreCorsa under CC BY 4.0. |

[Formula credits](../CREDITS.md) · [Mercedes source, attribution and licence](../public/cars/amg-gt3-evo/model/NOTICE.txt) · [LC-LMDH source, attribution and licence](../public/cars/lc-lmdh/model/NOTICE.txt)

## Other upstream cars

| Cars | Rights evidence for the original assets |
| --- | --- |
| BMW M4 GT3 Evo | Ddiaz Design credits a Need for Speed Mobile model. The uploader’s CC label does not establish permission from the game’s rights holder. [Model author’s description](https://api.sketchfab.com/v3/models/113f83dd87064697a5ec2511d280b9d5) |
| Suzuki Liana 1.6 | LibreCorsa identifies the body as a Forza Motorsport 4 conversion and documents the missing redistribution rights. [Upstream credits](https://github.com/librecorsa/librecorsa/blob/main/CREDITS.md) |
| MTRacing 496R, F1 2007, Nissan Skyline R33 JGTC and R32 JTCC | The credited permissions cover use by LibreCorsa. A grant for Spec Builds to redistribute the original models and liveries could not be verified. [Upstream catalogue and model credits](https://librecorsa.org/cars) |
| BMW M1 Procar, Porsche 934 Turbo RSR, Volkswagen Scirocco GTX 16V, Chaparral 2D and 2D 427 | These are multi-author conversions used by LibreCorsa with permission. A grant for this fork could not be verified. The Scirocco author also credits Forza Motorsport 7 for its original mesh. [Scirocco author’s release](https://www.gtplanet.net/forum/downloads/volkswagen-scirocco-gtx-16v.6763/) · [Upstream catalogue](https://librecorsa.org/cars) |

## Audio and tyres

LibreCorsa credits TRR for its hosted Mercedes audio. Bimbalanch’s Engine Lab audio grant applies specifically to LibreCorsa. Spec Builds generates both V8 banks from mathematical waveforms and seeded noise. The GT3 uses a cross-plane pulse pattern. The prototype uses a flat-plane pulse pattern and a separate motor layer driven by simulated hybrid power. These sounds are approximations. Both cars use the tyres included in their respective licensed models. [Generator](../scripts/audio/synth_spec_v8.py) · [Upstream sound and tyre credits](https://github.com/librecorsa/librecorsa/blob/main/CREDITS.md)

## Speed Dreams factory cars

The compact car models range from 150 to 334 kB. Factory paint textures retain 512 pixels on their longest side for the close bonnet view. The other car textures use at most 256 pixels. The original-detail models remain available. Factory cars keep separate personal bests and ghosts in browser storage and can race together in private rooms. Each car includes its factory body and paint, separate XML-derived physics, engine sample, garage portrait and compact texture edition. The driving guide uses the individual car’s mass, power within its rev range, aero fit and measured braking performance. Each conversion report lists the source revision, authors, component licences, source parameters, acceleration and braking checks. Source downloads contain the factory conversion inputs. The in-game car card links to the authors’ repository. Alternate liveries are outside this release.

Spec Builds shares the model and paint conversions, compact textures and portraits under the [Free Art License 1.3](https://artlibre.org/licence/lal/en/). The original XML and corresponding data retain [GPL-2.0-or-later](../public/spec-builds/gt/newcastle-fury/LICENSE-GPL-2.0-or-later.txt). Engine samples retain the original Free Art License or CC0 terms shown in each report. The original Lister Storm behind the Newcastle Fury is by Lukas and Lubos of Czech SCGT under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Each source archive includes the original input files and associated notices.

| Car | Conversion report | Editable inputs |
| --- | --- | --- |
| Newcastle Fury LS1 | [Physics, credits and licences](../public/spec-builds/gt/newcastle-fury/CONVERSION.md) | [Download](../public/spec-builds/gt/newcastle-fury/source.zip) |
| Boxer 96 LS-RSR | [Physics, credits and licences](../public/spec-builds/gt/boxer-96rsr/CONVERSION.md) | [Download](../public/spec-builds/gt/boxer-96rsr/source.zip) |
| Cavallo 360-R | [Physics, credits and licences](../public/spec-builds/gt/cavallo-360r/CONVERSION.md) | [Download](../public/spec-builds/gt/cavallo-360r/source.zip) |
| Morley R900 | [Physics, credits and licences](../public/spec-builds/gt/morley-r900/CONVERSION.md) | [Download](../public/spec-builds/gt/morley-r900/source.zip) |
| Vortex GT | [Physics, credits and licences](../public/spec-builds/gt/vortex-gt/CONVERSION.md) | [Download](../public/spec-builds/gt/vortex-gt/source.zip) |
| Sector P4 | [Physics, credits and licences](../public/spec-builds/gt/sector-p4/CONVERSION.md) | [Download](../public/spec-builds/gt/sector-p4/source.zip) |
| Boxer MTS | [Physics, credits and licences](../public/spec-builds/gt/boxer-ts/CONVERSION.md) | [Download](../public/spec-builds/gt/boxer-ts/source.zip) |
| Taipan LTS-R | [Physics, credits and licences](../public/spec-builds/gt/taipan-ltsr/CONVERSION.md) | [Download](../public/spec-builds/gt/taipan-ltsr/source.zip) |
