# Windows synthetic caption run

Run scripts/soak.py with Windows English OCR. The harness supplies five generated 1500 × 330 images, including a blank, to the real OCR and caption scheduler. One minute per profile. No game, live capture, graphical panel, overlay or model inference. Capture rate is synthetic and is unrelated to game FPS.

| Profile | Frames | OCR calls | Median OCR | P95 OCR | Outputs | Peak process RAM |
|---|---:|---:|---:|---:|---:|---:|
| Part I | 231 | 58 | 16 ms | 32 ms | 46 | 40.8 MiB |
| Part II Remastered | 232 | 58 | 16 ms | 31 ms | 46 | 41.2 MiB |

The clock has coarse resolution on this machine. Startup peaks reached 671 and 546 ms. Four distinct translations appeared per profile. Main harness CPU medians were 0.09% and 0.08% of the host. RAM and CPU exclude the separate OCR process. NVIDIA values in the adjacent JSON cover the entire first adapter, including unrelated desktop activity. They cannot establish game impact.

The test machine reported an i5-12400F and NVIDIA GeForce RTX 5060, not the requested Ti. Full game FPS and long-session stability remain open. Run the Arabic guide for the actual game.
