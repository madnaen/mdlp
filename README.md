# mdlp

A fast, tiny (`50 KB` stripped) **multi-platform media downloader CLI** written in [**Wang (`.wg`)**](https://github.com/karawangdev/wang).

## Features

- **Tiny native binary** (`50 KB` stripped, ~2–3 ms cold startup)
- **Multi-platform detection:** direct media (`.mp4`, `.webm`, `.mkv`, `.mov`, `.mp3`, `.m4a`, `.wav`, `.flac`, `.jpg`, `.png`, `.webp`), HLS playlists (`.m3u8`), YouTube, TikTok, Instagram, Threads, X / Twitter, and generic HTML pages
- **Smart extraction:** public `oEmbed` JSON (YouTube/TikTok), `og:video:secure_url` / `og:video` / `twitter:player:stream`, direct `.mp4` fallback scan, and `og:image` / `twitter:image` photo-post fallback
- **Safe streaming downloads:** resume (`-C -`), retries (`3x`), progress bar via system `curl`, and optional MP3 extraction / HLS remux (`-c copy`) via `ffmpeg`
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

Native POSIX TCP socket HTTP/1.1 fast path (`http://`, automatic `curl` fallback for `https://`, redirects, and chunked responses):

| Benchmark | `mdlp` (before, `curl`) | **`mdlp` (after, POSIX socket)** | Peak RAM |
| :--- | ---: | ---: | ---: |
| Cold startup (`--version`) | `3.58 ms` | **`2.52 ms`** | — |
| Help output (`--help`) | `2.47 ms` | **`2.44 ms`** | — |
| Local HTML extract + `-F` | `13.91 ms` | **`3.40 ms`** (`4.1×` faster) | — |
| Local HTML extract + `-j` | `14.03 ms` | **`3.40 ms`** (`4.1×` faster) | — |
| `10 MB` local HTTP download | `27.06 ms` | **`10.03 ms`** (`2.7×` faster, `~1.0 GB/s`) | **`1.55 MB`** |

## Current Scope (Honest Notes)

- On direct media downloads, HLS `.m3u8` remux, `og:video`/`og:image` extraction, and metadata queries, `mdlp` is fast and lightweight.
- Complex encrypted/signed stream deciphering (e.g., YouTube JS player ciphers, authenticated cookies, DASH muxing) is **not yet implemented** — YouTube currently supports fast `oEmbed` metadata.

## License

MIT — see [LICENSE](LICENSE).
