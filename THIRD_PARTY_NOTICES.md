# Third-party software and models

LayerFetch's own source code is MIT licensed. Third-party packages are **not**
relicensed and are downloaded separately by the installer.

| Dependency | Source | Upstream license | Distribution |
| --- | --- | --- | --- |
| Fastfetch | https://github.com/fastfetch-cli/fastfetch | MIT | Official GitHub release |
| WezTerm | https://github.com/wezterm/wezterm | MIT | Official release ZIP |
| OpenCV | https://github.com/opencv/opencv | Apache-2.0 | PyPI wheel |
| opencv-python-headless | https://github.com/opencv/opencv-python | MIT (packaging); OpenCV Apache-2.0 | PyPI wheel |
| NumPy | https://github.com/numpy/numpy | BSD-3-Clause | PyPI wheel |
| YuNet face detector | https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet | MIT, Shiqi Yu | Downloaded separately, SHA-256 validated |
| Anime face LBP cascade | https://github.com/nagadomi/lbpcascade_animeface | MIT, nagadomi | Downloaded separately, SHA-256 validated |

The anime cascade XML itself embeds its original MIT notice. The exact YuNet
model and XML hashes are pinned in `scripts/download-models.ps1`.
The installer uses HTTPS and verifies model SHA-256, the official Fastfetch
GitHub asset digest, and WezTerm's release checksum.

**Layer** is an independent, separately installed program and **required** for
LayerFetch to operate. Layer's source, binaries, images, and assets are not
distributed as part of LayerFetch. End users must obtain Layer independently.
