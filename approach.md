# Approach Document

## Data Model

The system stores the document in SQLite using three tables.

### Document

Stores document metadata and version.

### Node

Stores each section including:

- Heading
- Body
- Heading level
- Parent ID
- SHA256 content hash

### Selection

Stores user-created selections linked to a specific document version.

---

## Parsing Strategy

The parser reads the PDF using PyMuPDF.

Each heading matching the section-number pattern is treated as a new node.

The parser stores:

- Heading
- Body
- Level
- Hash

---

## Version Matching

Version matching is based on section headings.

If the heading exists in Version 1, hashes are compared.

Same hash → unchanged

Different hash → changed

Limitations:

If a heading changes completely, it is treated as a new section.

---

## LLM Prompt

Gemini receives the selected document text and generates five QA test cases containing

- Title
- Steps
- Expected Result

---

## Output Storage

Generated outputs are stored separately in JSON.

Each generation stores

- Selection ID
- Document Version
- Node IDs
- Content Hashes
- Generated Output

This allows staleness detection later.

---

## Staleness Detection

Each generation stores hashes of all selected nodes.

When requested later, current hashes are compared against stored hashes.

If any hash differs, the generation is marked stale.

---

# Decision Log

## 1. Most likely silent failure

Heading-based version matching.

If a section heading changes while content remains similar, it may not match correctly.

Future improvement:

Semantic matching using embeddings.

---

## 2. Simplicity vs correctness

Generated outputs are stored in JSON instead of MongoDB.

This keeps the project lightweight while maintaining the same storage logic.

---

## 3. Unsupported Input

Complex PDF layouts with multi-column formatting.

Current parser reads sequential text and may require manual adjustment for such layouts.