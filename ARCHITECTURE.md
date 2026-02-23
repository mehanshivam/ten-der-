# Tender Scraper Architecture

## Data Organization Strategy
To manage the complex and nested nature of tender documents downloaded from government portals, we employ a structured "Recursive Extraction" strategy. This ensures data integrity and ease of access for downstream processing.

### The Challenge
Tender downloads often come as a single ZIP file which may contain:
- PDF documents (Notices, BOQs)
- Excel spreadsheets (Financial bids)
- HTML files (Receipts)
- **Nested ZIP files** (Additional distinct document sets)

### 3. File Type Specifics

- **HTML Files**:
    - **Primary Source**: Contains the most structured metadata (Tender ID, Fee, Dates).
    - **Formats & Fingerprinting**: To build a robust Skill, we use "Portal Fingerprinting" rather than guessing strategies.
        1.  **CPPP**: Identified by `td_caption` and `td_field` classes.
        2.  **GeM**: Identified by "Bid Number: GEM/" text pattern.
        3.  **Rajasthan SPPP**: Identified by `table.example3`.
        4.  **Chhattisgarh (CHEPS)**: Identified by `td.fieldLabel`.
    - **Fragment Detection**:
        - **Problem**: Some HTML files are just download links (redirects).
        - **Solution**:
            1.  **Pre-computation**: Check file size (fragments are usually < 2KB).
            2.  **Content Scan**: If the body contains minimal text and a link to a PDF, flag as "Fragment".
            3.  **Action**: Skip HTML parsing and target the associated PDF immediately.
    - **Reporting**: Any file that fails Fingerprinting AND Fragment Detection must be reported to the `issues.csv` log for human review.

- **PDF Files**:
    - **Usage**: Critical for extracting data when the HTML is a "fragment" or missing.
    - **Content**: Detailed scope of work, technical specifications, and legal terms.

- **XLS Files**:
    - **Usage**: specialized for Bill of Quantities (BOQ) / Financial data.

Simply unzipping the main file often results in a cluttered directory or fails to expose the contents of nested archives, making automated analysis difficult.

### The Solution: `organize_tenders.py`
We utilize a custom script (`Tender247_Scraper/organize_tenders.py`) to enforce a strict directory hierarchy.

#### Logic flow:
1.  **Isolation**: For every downloaded file (e.g., `Tender_123.zip`), a dedicated directory is created with the same name (e.g., `downloads/Tender_123/`).
2.  **Extraction**: The contents of the main zip are extracted into this folder.
3.  **Recursive Discovery**: The script scans the extracted contents for *any* additional `.zip` files.
4.  **Nested Extraction**: If a nested zip is found (e.g., `195288442.zip`), a new subdirectory is created for it (e.g., `downloads/Tender_123/195288442/`), and its contents are extracted there. This process repeats recursively.

### Resulting File Structure
The `downloads/` directory follows this predictable schema:

```text
Tender247_Scraper/downloads/
├── Tender_1_97605995/              <-- Main Tender Directory
│   ├── Notice.pdf
│   ├── BOQ.xls
│   └── 195288442/                  <-- Nested Zip Directory (extracted)
│       ├── Technical_Specs.pdf
│       └── Annexure_A.pdf
├── Tender_2_97620396/
│   ├── ...
└── ...
```

This structure guarantees that:
1.  **No Collisions**: Files with identical names in different tenders (or nested zips) never overwrite each other.
2.  **Completeness**: All data is expanded and accessible without manual intervention.
3.  **Traceability**: Every file can be traced back to its parent container via the directory path.
