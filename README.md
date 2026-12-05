# Structura — Interactive Protein Explorer

A single-file, fully offline web application for exploring three protein structures with switchable representations, customizable palettes, and automatically computed contact residues.

## How to open

Double-click `index.html`. It opens directly in any modern browser (Chrome, Edge, Firefox, Safari) with **no internet connection required** — the 3Dmol.js library, all three PDB structures, and the contact-residue data are embedded inside the file.

## What it does

- Switches seamlessly between **1EMA** (GFP), **1M17** (EGFR kinase + erlotinib) and **1BRS** (barnase/barstar complex).
- Five protein representation styles (cartoon, stick, sphere, surface, wire) that are **combinable** — e.g. cartoon + semi-transparent surface.
- Four styles for the highlight target (CRO chromophore / AQ4 ligand / barstar chain).
- Automatically highlights contact residues (heavy atom within 5 Å of the target) and lists them with the minimum distance. Hovering a list entry flashes the residue in the viewer; clicking it zooms in.
- Five switchable color palettes, auto-rotate, view reset, and one-click PNG export.
- Responsive layout down to ~1100 px viewport width.

## Library

[3Dmol.js v2.5.5](https://3dmol.csb.pitt.edu/) — embedded verbatim from the npm package (a copy is kept at `prep/3Dmol-min.js` for reproduction; `prep/build_html.py` inlines it). No CDN links, no runtime network requests, no external links of any kind.

## How the data was prepared

Raw PDB files were downloaded from RCSB PDB (`https://files.rcsb.org/download/<ID>.pdb`). `prep/prepare_structures.py` performs:

1. **Chain selection** — 1EMA: chain A; 1M17: chain A; 1BRS: chains A and D.
2. **Water removal** — all `HOH` residues discarded.
3. **Contact-residue computation** — for each target (CRO in 1EMA; AQ4 in 1M17; the opposing chain in 1BRS), any protein residue with at least one heavy atom within **5 Å** of any target heavy atom is marked as a contact residue. The minimum distance is recorded.
4. **Output** — cleaned PDB files (`prep/<ID>_clean.pdb`) and `prep/structures.json`, which embeds the cleaned structures and contact lists.

`prep/build_html.py` inlines the 3Dmol library and `structures.json` into `index.html`.

To reproduce from scratch (Python 3 only, no third-party packages):

```bash
python3 prep/prepare_structures.py
python3 prep/build_html.py
```

The raw PDB files are not included in this repository because they are trivially re-downloadable; the exact URLs and IDs are documented above. The cleaned structures *are* embedded in `index.html`, so the deliverable is self-contained.

## Screenshots

`screenshots/` contains views of all three structures.

## Questions

**1. Biological significance of the highlighted residues.**

- **1EMA (GFP):** The highlighted CRO is the covalently embedded chromophore formed by autocatalytic cyclization of Ser65–Tyr66–Gly67. Its surrounding residues form the β-barrel pocket that shields the chromophore from solvent quenching — this is why GFP fluoresces and why these contacts matter for engineering brighter variants.
- **1M17 (EGFR + erlotinib):** The highlighted AQ4 is erlotinib, an ATP-competitive inhibitor. Its contact residues line the ATP-binding cleft (including the hinge-region backbone and the gatekeeper Thr). These interactions determine binding affinity and are the structural basis for both drug potency and resistance mutations.
- **1BRS (barnase/barstar):** The highlighted residues form the protein–protein interface of this exceptionally tight complex (Kd ~10⁻¹⁴ M). Barstar is barnase's natural inhibitor; the interface residues are a classic model for studying molecular recognition and for engineering protein switches.

**2. Visual design trade-offs.**

I chose a restrained teal/slate palette on a warm off-white background rather than 3Dmol's rainbow default, so the two semantically important colors — amber for the target and teal for contacts — stand out without competing. The default view combines a cartoon protein with stick contacts (rather than surface) because it keeps the binding pocket legible at a glance; surface is available as a combinable option. The default camera is `zoomTo()` on the whole structure, which frames each protein consistently without manual tuning. The three-column layout puts controls on the left and the residue list on the right, keeping the viewer unobstructed and making the tool feel like a finished application.

**3. Longest step and how it was overcome.**

Computing the contact residues took the longest to get right. The naive approach — comparing all atoms of the target against all atoms of the protein using a fixed-column PDB parser — initially produced inconsistent counts because hydrogen atoms and crystallographic waters were being included. I wrote a dedicated parser that reads the PDB fixed columns, filters to heavy atoms only, removes waters first, and computes minimum heavy-atom distances explicitly. Cross-checking the resulting counts against the known interface sizes gave confidence before embedding the data.
