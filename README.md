# GIA Clecim Press – Brochure & Static QR Code

Static landing page and print-ready QR codes for the **GIA Clecim Press – Extrusion System & Technology** technical brochure, hosted on GitHub Pages.

- **Live URL:** https://varadahumane.github.io/gia-brochure/
- **Landing page:** [`index.html`](index.html) — mobile-first card with **View PDF** (`target="_blank"`), **Download PDF** (`4.6 MB`), and an inline desktop preview (`min-width: 900px`).
- **Brochure file:** [`brochure.pdf`](brochure.pdf)

## Generated QR Files

- `qr_plain.png` — High-resolution black-on-white QR code (`2009 × 2009` px, error correction Q, 4-module quiet zone)
- `qr_plain.svg` — Scalable vector QR code
- `qr_poster.png` — Printable poster (`2480 × 3508` px at 300 DPI, A4 `210 mm × 297 mm`, scales cleanly to A5 `148 mm × 210 mm`)
- `qr_poster.pdf` — Print-ready PDF version of the poster

## Updating the Brochure PDF

Because the QR codes encode the static landing page URL (`https://varadahumane.github.io/gia-brochure/`), **you never need to reprint the QR codes when updating the PDF**:

1. Replace `brochure.pdf` in the repository root with the new PDF (keep the exact filename `brochure.pdf`).
2. Update the hardcoded file size in MB inside `index.html` (in the `<span class="file-size">` element and `og:description` meta tag).
3. Commit and push to `main`. GitHub Actions will automatically redeploy the updated site:
   ```bash
   git add brochure.pdf index.html
   git commit -m "Update brochure PDF"
   git push
   ```

## Regenerating the QR Codes

1. Install dependencies (or use the existing `.venv`):
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install qrcode pillow
   ```
2. Edit `URL` at the top of `make_qr.py` if the hosting URL ever changes.
3. Run:
   ```bash
   .venv/bin/python make_qr.py
   ```
