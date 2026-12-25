# BuildAudit Pro

Review a construction estimate before sending a bid. Trace a flagged amount back to its Excel row, compare contractor prices and quantities, and see which rooms share a floor finish.

**Python · SQLite · Three.js · Excel · PDF** · English and Russian · [Руководство на русском](README.ru.md)

![Estimate overview with room selection and cost breakdown](docs/overview.png)

## Try a review in one minute

1. Download the [project ZIP](https://github.com/grisha8607/buildaudit-pro/archive/refs/heads/main.zip) and extract it. On Windows with Python 3.11, run **Start.cmd**. The first launch installs dependencies in a local virtual environment and retrieves the two public workbooks from the portfolio. File hashes are checked before use. Subsequent launches work offline. Keep the console open.
2. Select **AURELIA 840**, click room **201** and open **BOQ 10**. Review the materials behind the engineered oak flooring. The room amount is allocated by floor area.
3. Save a snapshot, then open **Versions** to compare it with another estimate. **Reports** exports the findings, line items and active comparison to XLSX or PDF.

| Included case study | Scope | Tender before tax | Rows screened | Formulas scanned |
| --- | --- | ---: | ---: | ---: |
| [AURELIA 840](https://github.com/grisha8607/grisha8607/blob/main/construction-estimating/eu/AURELIA-840-R03.xlsx) | Boutique hotel refurbishment · 840 m² | €340,942.96 | 168 | 1,844 |
| [PRIME 280](https://github.com/grisha8607/grisha8607/blob/main/construction-estimating/us/PRIME-280-R03.xlsx) | Office fit-out · 3,014 ft² | $152,987.90 | 68 | 811 |

These portfolio estimates use assumed rates. The row counts include both work items and purchasing records. Material purchases already included in direct costs are counted once in the tender.

## What the checks catch

For a line with 10 m² at €5 and a recorded amount of €60, the audit reports a **+€10 difference**. It also flags missing prices, zero or negative quantities, potential duplicates and conflicting units. The supplied R03 workbooks use a separate direct-cost check that adds materials, labour, plant and shipping.

For your own trusted XLSX files, recalculate and save in Excel first. Select a flat item sheet, map five columns and optionally merge sheets with matching headers. Remove subtotals before importing. Formula screening covers all sheets and checks stored errors, missing cached values, external references, direct self-references and hidden rows or columns. It does not recalculate formulas or verify market rates and scope completeness.

Compare bids in the same currency. Matching uses the item description, zone and unit. Repeated matches require manual review.

## Explore the building

![Three.js guest floor with selectable components](docs/floor.png)

Rotate the schematic floor, hide walls or furniture, and select an element. A flagged finish can affect multiple rooms. The plan reflects the two included case studies. Importing an arbitrary spreadsheet does not generate geometry.

<details>
<summary>Open a Blender asset in the GLB viewer</summary>

Choose **+ GLB** and select [Reception.glb](Reception.glb). The standalone viewer accepts self-contained GLB files. Imported meshes have no automatic cost mapping.

![Reception counter exported from Blender](docs/reception.png)
</details>

## Local setup

Run these commands from the extracted project directory in a Python virtual environment.

```bash
python -m pip install -r requirements.txt
python server.py
```

Open the loopback address printed in the console. The HTML file needs the local server. Saved snapshots live in an unencrypted SQLite database under the user's local application data directory. Keep original files separately. Optional Ollama reviews use qwen2.5:3b on localhost and send only the selected line or a summary with up to 15 findings. Review generated explanations independently.

## Development and verification

Edit source.html and more.js, then run the build and browser checks.

```bash
python setup_samples.py
python -m pip install playwright
python -m playwright install chromium
python check.py
```

The Chromium workflow exercises snapshot comparison, report downloads, multi-sheet import and a broken reference. Screenshots above come from the running app. Windows startup and the optional Ollama integration still need on-device verification.

Third-party notices are included for [Three.js](vendor/LICENSE) and [DejaVu Sans](vendor/font-license.txt).

---

**Grigor Apinyan** · Available for remote work and freelance projects  
[apinyangrigor@gmail.com](mailto:apinyangrigor@gmail.com) · [LinkedIn](https://www.linkedin.com/in/grigor-apinyan-967949444/)
