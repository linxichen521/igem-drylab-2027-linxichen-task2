#!/usr/bin/env python3
"""
PDB preprocessing for Task 2: Interactive Protein Structure Visualization.
For each structure: keep specified chains, remove waters, identify highlight target,
and compute contact residues (heavy atom within 5 A of target).
Outputs: cleaned PDB files + a JSON data file with embedded structures and contact info.
"""
import json
import math
import os
import re

RAW_DIR = "D:/WorkBuddyWorkSpace/iGEM-DryLab/_raw_pdb"
OUT_DIR = "D:/WorkBuddyWorkSpace/iGEM-DryLab/linxichen/task2/prep"

# PDB fixed-column parsing
# ATOM/HETATM record layout (0-based indices):
#  0:6   record
#  6:11  serial
# 12:16  atom name
# 16:17  altLoc
# 17:20  resName
# 21:22  chainID
# 22:26  resSeq
# 30:38  x, 38:46 y, 46:54 z
# 54:60  occupancy
# 60:66  b-factor
# 76:78  element

def parse_pdb(path):
    atoms = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.startswith(("ATOM  ", "HETATM")):
                continue
            rec = line[:6].strip()
            name = line[12:16].strip()
            alt = line[16:17].strip()
            resn = line[17:20].strip()
            chain = line[21:22].strip()
            try:
                resi = int(line[22:26])
            except ValueError:
                continue
            try:
                x = float(line[30:38]); y = float(line[38:46]); z = float(line[46:54])
            except ValueError:
                continue
            elem = line[76:78].strip().upper()
            if not elem:
                elem = re.sub(r"[0-9]", "", name).strip().upper()
            atoms.append({
                "record": rec, "name": name, "alt": alt, "resn": resn,
                "chain": chain, "resi": resi, "x": x, "y": y, "z": z, "elem": elem,
                "line": line.rstrip("\n"),
            })
    return atoms


def format_pdb_line(a, serial=None):
    """Render an atom dict back to a fixed-column PDB line."""
    line = "%-6s%5s %-4s%1s%3s %1s%4d    %8.3f%8.3f%8.3f%6.2f%6.2f          %2s\n" % (
        "ATOM" if a["record"] == "ATOM" else "HETATM",
        str(serial if serial is not None else 1).rjust(5),
        a["name"].ljust(4)[:4],
        a["alt"] or " ",
        a["resn"].rjust(3)[:3],
        a["chain"] or " ",
        a["resi"],
        a["x"], a["y"], a["z"],
        1.00, 0.00,
        a["elem"].rjust(2)[:2],
    )
    return line


def dist(a, b):
    return math.sqrt((a["x"] - b["x"])**2 + (a["y"] - b["y"])**2 + (a["z"] - b["z"])**2)


def compute_contacts(atoms, target_pred, protein_pred, cutoff=5.0):
    """Contact residue: any heavy atom within cutoff of any target heavy atom."""
    targets = [a for a in atoms if target_pred(a) and a["elem"] != "H"]
    proteins = [a for a in atoms if protein_pred(a) and a["elem"] != "H"]
    contacts = {}
    for t in targets:
        for p in proteins:
            d = dist(t, p)
            if d <= cutoff:
                key = (p["chain"], p["resi"], p["resn"])
                if key not in contacts or d < contacts[key][0]:
                    contacts[key] = (d, t["resn"])
    return contacts


# ---- Structure definitions ----
# 1EMA: GFP, keep chain A, remove water, highlight CRO (covalently embedded chromophore)
# 1M17: EGFR kinase + erlotinib (AQ4), keep chain A, remove water, highlight ligand AQ4
# 1BRS: Barnase (A) + barstar (D), keep chains A and D, remove water,
#       highlight residues on A near D and residues on D near A

def build_1ema(atoms):
    kept = [a for a in atoms if a["chain"] == "A" and a["resn"] not in ("HOH",)]
    target = [a for a in kept if a["resn"] == "CRO"]
    contacts = compute_contacts(
        kept,
        lambda a: a["resn"] == "CRO",
        lambda a: a["record"] == "ATOM" and a["resn"] != "CRO",
    )
    return kept, target, contacts


def build_1m17(atoms):
    kept = [a for a in atoms if a["chain"] == "A" and a["resn"] != "HOH"]
    target = [a for a in kept if a["resn"] == "AQ4"]
    contacts = compute_contacts(
        kept,
        lambda a: a["resn"] == "AQ4",
        lambda a: a["record"] == "ATOM" and a["resn"] != "AQ4",
    )
    return kept, target, contacts


def build_1brs(atoms):
    kept = [a for a in atoms if a["chain"] in ("A", "D") and a["resn"] != "HOH"]
    # target = chain D atoms (barstar); contacts on chain A
    contacts_a = compute_contacts(
        kept,
        lambda a: a["chain"] == "D",
        lambda a: a["chain"] == "A",
    )
    # target = chain A atoms (barnase); contacts on chain D
    contacts_d = compute_contacts(
        kept,
        lambda a: a["chain"] == "A",
        lambda a: a["chain"] == "D",
    )
    contacts = {}
    for k, v in contacts_a.items():
        contacts[k] = v
    for k, v in contacts_d.items():
        contacts[k] = v
    target = [a for a in kept if a["chain"] == "D"]
    return kept, target, contacts


def main():
    configs = [
        ("1EMA", build_1ema, "CRO", "GFP chromophore"),
        ("1M17", build_1m17, "AQ4", "Erlotinib (AQ4)"),
        ("1BRS", build_1brs, "Chain D (barstar)", "Barnase-barstar interface"),
    ]
    result = {}
    for pdb_id, builder, target_label, desc in configs:
        atoms = parse_pdb(os.path.join(RAW_DIR, pdb_id + ".pdb"))
        kept, target, contacts = builder(atoms)
        # build cleaned PDB text
        lines = []
        for i, a in enumerate(kept, 1):
            lines.append(format_pdb_line(a, i))
        lines.append("END\n")
        pdb_text = "".join(lines)
        out_path = os.path.join(OUT_DIR, pdb_id + "_clean.pdb")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(pdb_text)

        contact_list = []
        for (chain, resi, resn), (d, tgt) in sorted(contacts.items(), key=lambda kv: (kv[0][0], kv[0][1])):
            contact_list.append({"chain": chain, "resi": resi, "resn": resn, "dist": round(d, 2)})

        result[pdb_id] = {
            "id": pdb_id,
            "description": desc,
            "targetLabel": target_label,
            "atomCount": len(kept),
            "targetAtomCount": len(target),
            "contactCount": len(contact_list),
            "contacts": contact_list,
            "contactsByChain": {
                ch: [c for c in contact_list if c["chain"] == ch]
                for ch in sorted(set(c["chain"] for c in contact_list))
            },
            "pdb": pdb_text,
        }
        print("%s: %d atoms, %d target atoms, %d contact residues -> %s" % (
            pdb_id, len(kept), len(target), len(contact_list), out_path))

    with open(os.path.join(OUT_DIR, "structures.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, separators=(",", ":"))
    print("structures.json written:", os.path.getsize(os.path.join(OUT_DIR, "structures.json")), "bytes")


if __name__ == "__main__":
    main()
