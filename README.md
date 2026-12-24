# mdlp

A fast, tiny (`51 KB` stripped) **multi-platform media downloader CLI** written in [**Wang (`.wg`)**](https://github.com/karawangdev/wang).

## Features

- **Tiny native binary** (`51 KB` stripped, `2.32 ms` cold startup on macOS)
- **Multi-platform detection & extraction:**
  - **Direct media:** `.mp4`, `.webm`, `.mkv`, `.mov`, `.mp3`, `.m4a`, `.wav`, `.flac`, `.jpg`, `.png`, `.webp`
  - **HLS playlists:** `.m3u8` remuxed via `ffmpeg -c copy` (zero re-encoding)
  - **X / Twitter:** public `api.fxtwitter.com` JSON resolver (author, text, MP4 video & photo URLs)
  - **TikTok:** public `oEmbed` + HTML `playAddr` / `downloadAddr` / `og:video` / `og:image`
  - **Instagram & Threads:** browser-UA HTML `og:video` / `video_url` / `og:image` / `display_url`
  - **YouTube:** public `oEmbed` metadata (`106 ms` live)
  - **Generic HTML:** `og:video:secure_url`, `og:video:url`, `og:video`, `twitter:player:stream`, `.mp4`/`.m3u8` scan, and `og:image` fallback
- **Safe streaming downloads:** native POSIX TCP socket HTTP/1.1 fast path (`http://`), automatic `curl` fallback (`https://`, redirects, chunked, resume `-C -`, retries `3x`), and optional MP3 extraction (`-x`) via `ffmpeg`
- **Format listing & JSON output:** `-F` / `--list-formats`, `--info`, and `-j` / `--json`

## Requirements

- [`wangc`](https://github.com/karawangdev/wang) (`>= 0.1.1`) to build from source
- `curl` (pre-installed on macOS and most Linux distros)
- `ffmpeg` (optional, required for `-x`/`--audio` and `.m3u8` HLS streams)

## Build & Install

```sh
make          # builds stripped native ./mdlp (50 KB)
make test     # runs local HTTP smoke tests
make install  # installs to ~/.local/bin/mdlp
```

## Usage

```sh
mdlp <url>                          # download best detected media
mdlp <url> -o output.mp4            # custom output filename
mdlp <url> -F                       # list discovered formats
mdlp <url> -x                       # extract audio to MP3 (ffmpeg)
mdlp <url> --info                   # print metadata without downloading
mdlp <url> -j                       # print metadata as JSON
```

## Benchmarks (Apple Silicon macOS)

![mdlp vs Mediora and yt-dlp](assets/benchmarks.svg)

Native POSIX TCP socket HTTP/1.1 fast path (`http://`, automatic `curl` fallback for `https://`, redirects, and chunked responses):

| Benchmark | `mdlp` (before, `curl`) | **`mdlp` (after, POSIX socket)** | Peak RAM |
| :--- | ---: | ---: | ---: |
| Cold startup (`--version`) | `3.58 ms` | **`2.52 ms`** | — |
| Help output (`--help`) | `2.47 ms` | **`2.44 ms`** | — |
| Local HTML extract + `-F` | `13.91 ms` | **`3.40 ms`** (`4.1×` faster) | — |
| Local HTML extract + `-j` | `14.03 ms` | **`3.40 ms`** (`4.1×` faster) | — |
| `10 MB` local HTTP download | `27.06 ms` | **`10.03 ms`** (`2.7×` faster, `~1.0 GB/s`) | **`1.55 MB`** |
| **Live YouTube audio (`-x`, 197 KB MP3)** | — | **`10,742 ms`** *(network + ffmpeg)* | **`13.77 MB`** |

Reproduce local benchmarks anytime via `make bench` (`scripts/bench.py`).

## Current Scope (Honest Notes)

- On direct media downloads, HLS `.m3u8` remux, `og:video`/`og:image` extraction, X/Twitter (`fxtwitter`), TikTok (`tikwm`), and YouTube Innertube streams (`-x` audio & video), `mdlp` works natively without Python.
- Adaptive video+audio muxing (`1080p+`) and authenticated/cookie-gated sites are **not yet implemented**.

## License

MIT — see [LICENSE](LICENSE).
