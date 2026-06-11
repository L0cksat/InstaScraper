# InstaScraper

<p align="center">
  <img src="static/instascraper_logo.png" alt="InstaScraper Logo" width="400">
</p>

<p align="center">
  <img src="https://img.shields.io/github/v/release/L0cksat/InstaScraper" alt="GitHub Release">
  <img src="https://img.shields.io/github/license/L0cksat/InstaScraper" alt="License">
  <img src="https://img.shields.io/badge/python-3.8%2B-blue" alt="Python Version">
</p>

Instagram scraper that downloads posts from a target profile and generates markdown output with embedded images and OCR-extracted text.

> **Legal Disclaimer**
>
> This tool is intended for **educational, archival, and study purposes only**. Users are solely responsible for ensuring their use of this tool complies with Instagram's Terms of Service and all applicable laws in their jurisdiction. The downloaded content remains the property of its respective creators and rights holders. The author assumes **no liability** for any misuse, copyright infringement, or legal consequences arising from the use of this software.

## Features

- Login with session persistence (avoids repeated 2FA prompts)
- Search for any Instagram profile by username
- Target a range of posts (from/to) with automatic pagination
- Download all images from a post (handles single images and sidecars)
- OCR text extraction from images (auto-detects Tesseract installation)
- Markdown report generation with image embedding
- Scrambled text detection — embeds images directly when OCR quality is too low
- Configurable threshold via environment variable
- Environment variable support via `.env` file (credentials, settings)
- Flask web GUI with Tailwind CSS and custom fonts
- Visible error messages on the GUI when scraping fails
- Desktop executables via PyInstaller (both CLI and GUI)

## Prerequisites

- **Tesseract-OCR** — required for image text extraction. Download and install from [GitHub UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki) or the [official repository](https://github.com/tesseract-ocr/tesseract). Ensure the installation path is added to your system's `PATH` or configured in the OCR service.

## Setup

```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

## Configuration (`.env`)

| Variable | Required | Default | Description |
|---|---|---|---|
| `LOGIN_USER` | Yes | — | Instagram account username |
| `LOGIN_PASSWORD` | Yes | — | Instagram account password |
| `OCR_THRESHOLD` | No | `0.6` | Letter ratio threshold (0–1). Texts below this ratio are considered garbled and the image is embedded instead. |

## Usage

### CLI

```bash
python main.py
```

You will be prompted for:
1. A username to search
2. The start post number
3. The end post number

Credentials and 2FA are handled on first run; subsequent runs reuse the saved session.

Output is printed to the console as markdown.

### Desktop executables (PyInstaller)

Pre-built executables are available in the `dist/` folder:

#### CLI (`dist/main.exe`)

```bash
dist\main.exe
```

#### Web GUI (`dist/app.exe`)

```bash
dist\app.exe
```

Open `http://127.0.0.1:5000/home` in your browser.

To build from source (requires Tesseract-OCR installed):

```bash
pip install pyinstaller
pyinstaller --onefile main.py
pyinstaller --onefile --add-data "templates;templates" app.py
```

### Web GUI (from source)

```bash
python app.py
```

Open `http://127.0.0.1:5000/home` in your browser.
1. Navigate to the **Search** page
2. Enter an Instagram username and a post range (from/to)
3. Click **Search** to scrape
4. Preview the result as rendered HTML
5. Click **Download** to save the raw markdown file

## Project Structure

```
├── app.py                   # Flask web GUI — routes, post processing, image serving
├── main.py                  # CLI entry point + post_processor() reusable function
├── instagram_services.py    # Post processing, image download
├── markdown_service.py      # Markdown generation with image embedding
├── storage_service.py       # File and directory management
├── ocr_service.py           # OCR text extraction from images
├── templates/               # Flask Jinja2 templates (base, home, scraping, result)
│   ├── base.html
│   ├── home.html
│   ├── scraping.html
│   └── result.html
├── static/                  # Static assets (logo, etc.)
├── tests/                   # Scratch scripts used during development
├── dist/                    # PyInstaller executables (CLI + GUI)
├── results/                 # Generated output (gitignored)
├── images/                  # Source images (logo, etc.)
├── .env                     # Credentials and configuration (gitignored)
└── .gitignore
```

## File Tree
```
├── 📁 images
├── 📁 static
│   └── 🖼️ instascraper_logo.png
├── 📁 templates
│   ├── 🌐 base.html
│   ├── 🌐 home.html
│   ├── 🌐 result.html
│   └── 🌐 scraping.html
├── 📁 tests
│   ├── 🐍 test_diag.py
│   ├── 🐍 test_iphone.py
│   ├── 🐍 test_iphone2.py
│   ├── 🐍 test_ocr.py
│   ├── 🐍 test_profile.py
│   └── 🐍 test_search.py
├── ⚙️ .gitignore
├── 📝 README.md
├── 🐍 app.py
├── 🐍 instagram_services.py
├── 🐍 main.py
├── 🐍 markdown_service.py
├── 🐍 ocr_service.py
├── 📄 requirements.txt
└── 🐍 storage_service.py
```
---
*Generated by FileTree Pro Extension*

## Architecture

1. **Search API** — `www.instagram.com/web/search/topsearch/` resolves a username to a user ID (`pk`)
2. **iPhone API** — `i.instagram.com/api/v1/feed/user/{pk}/` retrieves the user's post list
3. **Post processing** — each post is parsed via `instaloader.Post.from_iphone_struct()`, images are downloaded
4. **OCR** — text is extracted from each image; if the result is garbled (low letter-to-symbol ratio), the image is embedded directly instead
5. **Markdown output** — a `.md` file is generated with post metadata, captions, images, and detected text

## Known Issues

- `instaloader`'s `doc_id_graphql_query` endpoints return 400 (stale doc_ids). The web search API + iPhone API workaround bypasses this entirely.
- `Profile.from_username()` and `Profile.get_posts()` are broken for the same reason.
- `Profile.from_id()` and `test_login()` still work (use query_hash-based GET requests).
- Tesseract-OCR must be installed separately — it is not bundled with the PyInstaller executables.
- The iPhone API only returns ~12 posts per page; the pagination loop handles this transparently.

## Development Roadmap

- [x] Core CLI scraper with login, post targeting, OCR, and markdown output
- [x] Scrambled text detection — automatic image embedding when OCR quality is low
- [x] Configurable OCR threshold via environment variable
- [x] Flask GUI with Tailwind CSS — form input, result preview, markdown download
- [x] Post range support (from-to) instead of single post
- [x] Markdown-to-HTML conversion for browser preview
- [x] iPhone API pagination for full post range coverage
- [x] Visible error messages on GUI (flash + redirect)
- [x] Custom Google Fonts (Nunito + Outfit) via Tailwind config
- [x] Auto-detection of Tesseract-OCR installation path
- [x] PyInstaller desktop executables (CLI + GUI)
- [ ] Additional features TBD

## License

MIT License — Copyright (c) 2026 Stephen Nicholas Jones De Giorgi

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
