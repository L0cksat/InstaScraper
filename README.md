# InstaScraper

Instagram scraper that downloads posts from a target profile and generates markdown output with embedded images and OCR-extracted text.

## Features

- Login with session persistence (avoids repeated 2FA prompts)
- Search for any Instagram profile by username
- Target a specific post by number
- Download all images from a post (handles single images and sidecars)
- OCR text extraction from images
- Markdown report generation
- Scrambled text detection — embeds images directly when OCR quality is too low

## Prerequisites

- **Tesseract-OCR** — required for image text extraction. Download and install from [GitHub UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki) or the [official repository](https://github.com/tesseract-ocr/tesseract). Ensure the installation path is added to your system's `PATH` or configured in the OCR service.

## Setup

```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

You will be prompted for:
1. A username to search
2. The post number to retrieve

Credentials and 2FA are handled on first run; subsequent runs reuse the saved session.

## Project Structure

```
├── main.py                  # Entry point — auth, API calls, orchestration
├── instagram_services.py    # Post processing, image download
├── markdown_service.py      # Markdown generation with image embedding
├── storage_service.py       # File and directory management
├── ocr_service.py           # OCR text extraction from images
├── tests/                   # Scratch scripts used during development
├── results/                 # Generated output (gitignored)
└── .gitignore
```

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

## Development Roadmap

- [x] Core CLI scraper with login, post targeting, OCR, and markdown output
- [ ] Scrambled text detection — automatic image embedding when OCR quality is low
- [ ] GUI interface for easier interaction
- [ ] Additional features TBD

## License

MIT License — Copyright (c) 2026 Stephen Nicholas Jones De Giorgi

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
