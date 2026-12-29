"""
bio.py - all the DNA analysis functions used by SeqScope.

Every function takes plain Python strings / lists and returns plain results,
so each one can be explained (and tested) on its own.
"""
import pandas as pd

VALID_BASES = "ACGT"          # the four DNA bases
AMBIGUOUS = "N"               # N = unknown base (allowed, but flagged)
STOP_CODONS = ["TAA", "TAG", "TGA"]
START_CODON = "ATG"

# Standard genetic code: DNA codon -> amino acid (one letter). '*' means STOP.
CODON_TABLE = {
    "TTT": "F", "TTC": "F", "TTA": "L", "TTG": "L", "CTT": "L", "CTC": "L", "CTA": "L", "CTG": "L",
    "ATT": "I", "ATC": "I", "ATA": "I", "ATG": "M", "GTT": "V", "GTC": "V", "GTA": "V", "GTG": "V",
    "TCT": "S", "TCC": "S", "TCA": "S", "TCG": "S", "CCT": "P", "CCC": "P", "CCA": "P", "CCG": "P",
    "ACT": "T", "ACC": "T", "ACA": "T", "ACG": "T", "GCT": "A", "GCC": "A", "GCA": "A", "GCG": "A",
    "TAT": "Y", "TAC": "Y", "TAA": "*", "TAG": "*", "CAT": "H", "CAC": "H", "CAA": "Q", "CAG": "Q",
    "AAT": "N", "AAC": "N", "AAA": "K", "AAG": "K", "GAT": "D", "GAC": "D", "GAA": "E", "GAG": "E",
    "TGT": "C", "TGC": "C", "TGA": "*", "TGG": "W", "CGT": "R", "CGC": "R", "CGA": "R", "CGG": "R",
    "AGT": "S", "AGC": "S", "AGA": "R", "AGG": "R", "GGT": "G", "GGC": "G", "GGA": "G", "GGG": "G",
}


# 1 + 2. Read a FASTA file and extract identifier, description and sequence
def read_fasta(text):
    """Turn FASTA text into a list of records: {"id", "description", "sequence"}."""
    records = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue                                   # skip empty lines
        if line.startswith(">"):                       # a header line starts a new record
            header = line[1:].split(maxsplit=1)        # ">ID description" -> ["ID", "description"]
            seq_id = header[0] if header else "unnamed"
            used = [r["id"] for r in records]
            if seq_id in used:                         # same ID twice -> make it unique (ID_2, ID_3 ...)
                seq_id = f"{seq_id}_{used.count(seq_id) + 1}"
            records.append({
                "id": seq_id,
                "description": header[1] if len(header) > 1 else "",
                "sequence": "",
            })
        elif records:                                  # sequence lines belong to the last header
            records[-1]["sequence"] += line.upper().replace(" ", "")
    return records


# 3. Validate a sequence
def validate(sequence):
    """Return (status, message). Valid = only A/C/G/T, Ambiguous = also N, Invalid = anything else."""
    if sequence == "":
        return "Invalid", "Empty sequence"
    bad = sorted(set(ch for ch in sequence if ch not in VALID_BASES + AMBIGUOUS))
    if bad:
        return "Invalid", "Contains " + ", ".join(bad)
    if AMBIGUOUS in sequence:
        return "Ambiguous", f"Contains {sequence.count('N')} N (unknown) bases"
    return "Valid", "Only A, C, G, T"


# 4. Length and nucleotide composition
def count_bases(sequence):
    """Count each base. 'Other' collects any invalid characters."""
    counts = {base: sequence.count(base) for base in "ACGTN"}
    counts["Other"] = len(sequence) - sum(counts.values())
    return counts


# 5. GC and AT content (percent of the A/C/G/T bases)
def gc_content(sequence):
    c = count_bases(sequence)
    total = c["A"] + c["C"] + c["G"] + c["T"]
    return round(100 * (c["G"] + c["C"]) / total, 2) if total else 0.0


def at_content(sequence):
    c = count_bases(sequence)
    total = c["A"] + c["C"] + c["G"] + c["T"]
    return round(100 * (c["A"] + c["T"]) / total, 2) if total else 0.0


# 6. Complement and reverse complement
PAIRS = {"A": "T", "T": "A", "G": "C", "C": "G", "N": "N"}


def complement(sequence):
    return "".join(PAIRS.get(base, base) for base in sequence)


def reverse_complement(sequence):
    return complement(sequence)[::-1]


# 7. Transcription: DNA -> RNA (T becomes U)
def transcribe(sequence):
    return sequence.replace("T", "U")


# 8. Translation: DNA -> protein, reading 3 bases (one codon) at a time
def translate(sequence):
    protein = ""
    for i in range(0, len(sequence) - 2, 3):
        codon = sequence[i:i + 3]
        protein += CODON_TABLE.get(codon, "X")         # X = codon with an unknown base
    return protein


# 9. Start and stop codons
def find_codons(sequence):
    """Every ATG / TAA / TAG / TGA in the sequence with its position (1 = first base)."""
    found = []
    for i in range(len(sequence) - 2):
        codon = sequence[i:i + 3]
        if codon == START_CODON:
            found.append({"Codon": codon, "Type": "Start", "Position": i + 1})
        elif codon in STOP_CODONS:
            found.append({"Codon": codon, "Type": "Stop", "Position": i + 1})
    return found


# 10. Motif search
def find_motif(sequence, motif):
    """All start positions (1-based) where the motif appears. Overlapping matches count."""
    positions = []
    start = sequence.find(motif)
    while start != -1:
        positions.append(start + 1)
        start = sequence.find(motif, start + 1)
    return positions


# 11. Compare two sequences
def similarity(seq1, seq2):
    """Percent of positions with the same base, over the length of the shorter sequence."""
    length = min(len(seq1), len(seq2))
    if length == 0:
        return 0.0
    same = sum(1 for i in range(length) if seq1[i] == seq2[i])
    return round(100 * same / length, 1)


# One table with every number SeqScope shows
def summary_table(records):
    rows = []
    for r in records:
        seq = r["sequence"]
        counts = count_bases(seq)
        status, message = validate(seq)
        rows.append({
            "ID": r["id"], "Description": r["description"], "Length": len(seq),
            "A": counts["A"], "C": counts["C"], "G": counts["G"], "T": counts["T"], "N": counts["N"],
            "GC %": gc_content(seq), "AT %": at_content(seq),
            "Status": status, "Note": message,
        })
    return pd.DataFrame(rows)
