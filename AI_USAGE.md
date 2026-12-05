# AI Usage

This submission was developed with AI assistance (Claude, via WorkBuddy). Per the assessment guidelines, this file documents exactly what was AI-generated and the environment used.

## Environment & model

- **Model:** Claude (Anthropic), running in WorkBuddy Desktop
- **Date:** 2026-12-01
- **Local environment:** Python 3.13 (WorkBuddy bundled), Node.js 22.22.2, Chrome for screenshot verification
- **AI-assisted tools used:** code generation, PDB text parsing, browser automation for visual verification

## What was AI-generated

| Component | Extent of AI generation |
|---|---|
| `index.html` (UI/CSS/JS) | **Fully AI-generated** from the task specification. I provided the design direction (three-column layout, restrained palette, combinable styles, residue list), and the AI wrote all HTML, CSS and JavaScript. |
| `prep/prepare_structures.py` | **Fully AI-generated.** I asked for a dependency-free Python script to parse fixed-column PDB files, filter chains/waters, and compute 5 Å heavy-atom contacts. |
| `prep/build_html.py` | **Fully AI-generated.** Inlines the 3Dmol library and JSON data into the standalone HTML. |
| 3Dmol.js library | Third-party library, downloaded unmodified from the npm package `3dmol@2.5.5`. |
| PDB files | Downloaded unmodified from RCSB PDB. |
| README.md | **Fully AI-generated** by the AI summarizing the workflow and drafting answers to the three questions. I reviewed the content for accuracy. |
| Screenshots | Captured automatically by an AI-driven headless Chrome script. |

## Pitfalls encountered and how they were resolved

1. **Object keys starting with digits.** The first generated JavaScript used `1EMA:` as an object key, which is a syntax error. This produced a blank page. Fixed by quoting all PDB-ID keys (`'1EMA':`).
2. **Overlaid models.** The initial `render()` called `addModel()` once per chain and once per target, stacking three identical copies of the structure. The result was a visual mess. Fixed by calling `addModel()` exactly once and applying multiple style selectors via `setStyle()`.
3. **Style conflicts from `addStyle()`.** Repeated `addStyle()` calls with overlapping selectors caused the protein cartoon to be hidden. Fixed by applying all base styles in one `setStyle()` call with a selector array, then adding only the contact-residue highlights on top.
4. **CDN TLS failures.** Direct downloads from cdn.jsdelivr.net and cdnjs.cloudflare.com failed with TLS handshake errors. Fixed by retrieving the library with `npm pack 3dmol@2.5.5` instead.
5. **npm version mismatch.** The initially requested version `2.5.6` does not exist; `npm view 3dmol versions` showed the latest stable was `2.5.5`, which was used instead.

## Most effective prompts

- "Write a dependency-free Python script that parses fixed-column PDB ATOM/HETATM records, keeps only specified chains, removes waters, and reports residues with heavy atoms within 5 Å of a target ligand."
- "Build a single self-contained HTML file that inlines a JavaScript library and JSON data, with no external network requests. Use a three-column layout: controls left, viewer center, residue list right."
- "Render the same PDB model once, then apply multiple distinct styles to different atom selections without duplicating geometry."

## Human contribution

I selected Task 2, chose the three structures and their semantic roles, reviewed the visual design direction, verified the rendered output in a browser, and checked the biological claims in the README against my coursework knowledge.
