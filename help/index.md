# MD-indra-ocr Service

The **MD-indra-ocr** service uses **[Indra OCR](https://github.com/datalab-to/indra)**, a small and fast OCR model that runs on CPU, to turn images and PDFs into text. It reads printed text and handwriting in 80+ languages, and handles pages at any angle.

---

## Available Crunchers

### Images: `ocr_markdown`, `ocr_text`, `ocr_json`
Images are always OCRed. Choose Markdown for headings, lists and tables; text for plain text in
reading order; or JSON for lines, bounding boxes, layout blocks and confidences.

### PDFs: `pdf_markdown`, `pdf_text`, `pdf_json`
Choose Markdown, text or JSON output. Multi-page PDFs become a single output file.

* **PDF text source** — *Automatic* (default) uses reliable embedded text and OCRs the rest.
  *Always OCR* ignores embedded text; *Embedded text only* never runs OCR.
* **Max pages** — read only the first N pages (0 = all).

For Markdown and JSON, **Math as LaTeX** writes formulas as `$...$` (slower on pages with math),
and **Keep page headers and footers** retains running headers, footers and page numbers.
JSON has a `pages` list with lines, layout blocks, Markdown, rotation and timings.

Run image and PDF tasks on separate sets. For a mixed set, MessyDesk currently sends every file
in the set to the selected task.

## Limits
* Handwriting is supported but less accurate than printed text.
* Input files are limited to 100 MB per request.
* The models (about 1M parameters) are downloaded on the first run.

---

## External Resources
* [Indra OCR GitHub repository](https://github.com/datalab-to/indra)
