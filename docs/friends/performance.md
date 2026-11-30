# Friends edition performance and verification

The release build now passes the LC26 body through LibreCorsa’s meshoptimizer conversion. The authored file remains available to the car tools. The download shrank from 6,393,876 to 2,039,876 bytes, saving 4,354,000 bytes per cold load. The model retains 48 mesh definitions, 57 triangle primitives, 177,190 triangles and its two textures. The existing compression suite checks metre-scale positions, node transforms and tyre dimensions.

## M5 benchmark

On 30 November 2026 the prior fork release (`fa33fe43a600d1502ea0006cb5af89eac0cc5c22`) and the friends edition ran consecutively in fresh Chrome 158 profiles on the same Apple M5 MacBook with 24 GB of physical memory. Each run used ANGLE Metal, a 1440 × 900 drawing buffer at pixel ratio 1, the High preset at 100%, the simulation worker and six cars at Kuwait Motor Town. A script started the race from the menu, engaged the simulator’s driving aid, recorded 31 seconds and then reloaded the page in the same profile. Both builds used equivalent local HTTP servers, browser caching and blocked service workers.

| Measurement | Prior release | Friends edition |
|---|---:|---:|
| Same-origin resource body bytes through the sample | 17,761,564 | 13,434,111 |
| LC26 model bytes | 6,393,876 | 2,039,876 |
| Navigation to ready, cold / warm | 840 / 654 ms | 806 / 667 ms |
| Warm resources served from browser cache | 98 of 101 | 99 of 103 |
| Frames sampled / mean FPS | 1,859 / 60.00 | 1,859 / 60.00 |
| Frame interval, median / p95 / p99 | 16.7 / 16.7 / 16.8 ms | 16.7 / 16.7 / 16.8 ms |
| Frame intervals over 50 ms during the sample | 0 | 0 |
| WebGL draws per frame, median / p95 | 531 / 717 | 540 / 717 |
| GPU timer, median / p95, 93 samples | 10.75 / 19.92 ms | 9.83 / 19.44 ms |
| Renderer main-thread task occupancy | 23.0% | 23.6% |
| Physics worker busy in the two settled 10-second windows | 13.8–14.0% | 13.6–14.3% |
| JS heap at end of measured window | 107.9 MB | 102.6 MB |
| Live WebGL textures / buffers / programs | 77 / 873 / 88 | 77 / 919 / 88 |

The full race load saved **4,327,453 bytes (24.4%)**, including the extra friends interface. Both recordings reached the display cadence. The built-in diagnostic also covered loading and game entry. Its first 10-second bin recorded seven intervals over 50 ms before and nine after, with a 200 ms maximum in both runs. Cold and warm timing are single loopback observations. Small differences in draw count, shader timing, heap and CPU can vary with race position and collection timing. The samples support a smaller download and comparable settled frame pacing. They do not establish a general speedup or eliminate the startup hitch. [Before measurement](evidence/benchmark-before.json) · [After measurement](evidence/benchmark-after.json)

A repeat after the final lobby and upload fixes measured **13,434,724 bytes**, **60.00 FPS**, **16.8 ms p99** and **zero intervals over 50 ms** in the 31-second driving window. It reached ready in 849 ms cold and 676 ms warm. The warm navigation transferred 32,012 bytes across 104 same-origin resource entries. The render used 534 draws at the median and 714 at p95. The renderer main thread was busy 24.0% of the window and the GPU timer measured 8.91 ms at the median and 20.41 ms at p95. The built-in entry bin still saw a 200 ms maximum. [Final build measurement](evidence/benchmark-final.json)

Chrome DevTools supplied renderer task time. WebGL disjoint timer queries sampled each twentieth frame’s draw work. The simulator supplied physics-worker timing. System-wide CPU use, GPU occupancy, board power, Windows GPUs and wide-area network latency were outside these measurements. The WebKit smoke test covered the garage on macOS. To repeat a measurement, serve the local build and run `node scripts/spec-builds/benchmark.mjs http://127.0.0.1:8791 .local/m5-benchmark.json` with other graphics workloads idle.

## Circuit rendering

| Asset | File bytes | Meshes | Triangle primitives | Triangles | Embedded images |
|---|---:|---:|---:|---:|---:|
| Kuwait main model | 2,798,208 | 134 | 134 | 264,566 | 14 |
| RISE main model, desktop | 17,171,884 | 166 | 227 | 921,710 | 67 |
| RISE main model, KTX2 | 18,601,336 | 166 | 227 | 921,710 | 67 |

The counts above are stored mesh primitives. Instanced grandstand seating and foliage have separate assets. The RISE KTX2 file uses more transfer bytes than the desktop WebP file and offers a substantial texture-memory saving on compatible hardware. Summing its 67 images’ actual dimensions and mip levels gives **120,804,852 bytes** at RGBA8 versus **30,204,144 bytes** at ASTC 4×4. These are calculated texture-storage costs. The driver controls actual GPU allocation. The browser selected and loaded both local versions during the lap tests.

Kuwait retains its existing batched meshes and instanced seats. Existing camera culling, opponent LOD, shadow proxies, desktop and touch defaults, asynchronous shader preparation and staggered reflection-probe updates handle visibility and render quality. The measured change affects the car download. Handling, physics frequency, high-preset shadows and reflections use the original implementation. The existing **Automatic quality** setting responds to sustained slow frames on the client. Its adjustments affect rendering.

## Garage and room costs

The livery studio loads on demand, redraws the preview in response to edits and rotation, and releases its WebGL renderer when closed. A pixel comparison of two primary colours confirmed real bodywork repainting on all four cars. Changed preview area ranged from 3.69% to 4.81% in Chrome and 3.48% to 4.71% in WebKit. The test excludes minor pixel differences.

Garage edits subscribe to the livery store, and the simulation applies paint changes directly to the car rig. The studio lives outside the high-frequency telemetry render path. The six-car run retained 88 compiled WebGL programs in each build. The two-car headless physics races ran at 64.9× real time on RISE GP, 62.1× on RISE Short and 38.7× in the AMG at Kuwait. [Headless race timing](evidence/headless-races.txt)

After the first preview and six additional open/close cycles, Chrome recorded eight WebGL contexts created and seven released, leaving the driving context. Collected JS heap at the six checkpoints ranged from 39.6 MB to 41.2 MB. A longer soak would be needed to establish a heap ceiling. [Chrome measurements](evidence/garage-chrome.json) · [WebKit measurements](evidence/garage-webkit.json)

Room appearances travel once per change or when introducing a driver. The existing 60 Hz WebRTC pose format carries movement. A normalized image is capped at 15 KiB, with a base64 representation of at most 20 KiB plus recipe fields. The private-room test exchanged an uploaded image, edited and removed designs, reconnected the two drivers and verified incoming paint control messages. The game’s separate same-browser transport stayed silent during the private session. [Private-room evidence](evidence/private-room.json)

Across 263.9 seconds of lobby, practice, qualifying and racing, the guest sent 1,432,097 bytes of binary state and 24,545 bytes of reliable control payloads. That averages 5.30 KiB/s of car state plus 93 bytes/s of control traffic. Browser instrumentation measured application payloads before WebRTC encryption and transport headers. The host finished 32.568 seconds ahead, returned to the room and continued classifying the guest from the lobby. [Host-first race and transport measurements](evidence/host-first.json) · [Guest’s final results](screenshots/05-guest-results.png)
