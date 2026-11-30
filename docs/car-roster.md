# Spec Builds car roster

This review covers the 15 built-in LibreCorsa cars. The garage bundles four original car models. The two Formula cars use LibreCorsa’s synthesized V6. Each new car uses a dedicated Spec Builds V8 sound bank with cockpit, exterior, throttle and overrun layers.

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
