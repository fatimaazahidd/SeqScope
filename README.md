# SeqScope: FASTA Sequence Analyzer (Python + Streamlit)

## How to run
```
pip install -r requirements.txt
streamlit run app.py
```
Open the link it prints, click **Sign up**, create an account, then **Log in**.
Use **Use the sample file** on Home if you do not have a FASTA file yet.

## Files (what each one does)
| File | Purpose |
|---|---|
| `app.py` | Start file: login check, sidebar menu, right-hand checklist, runs the chosen screen |
| `auth.py` | Sign up / log in. Accounts are saved in `users.json` with hashed (not plain) passwords |
| `bio.py` | All DNA analysis functions (requirements 1-11) |
| `charts.py` | Colours + the interactive bar charts (hover or click a bar for a message) |
| `report_maker.py` | Builds the PDF report (text, tables and the 4 charts) |
| `ui.py` | Shared look: light/dark colours, header, cards, tables, Back / Next buttons, checklist |
| `screens/*.py` | One file per screen: Home, 1 Sequences ... 7 Report |
| `data/sample_sequences.fasta` | Example file with 6 sequences (synthetic sample data) |

## Requirement -> where it is
| # | Requirement | Function (bio.py) | Screen |
|---|---|---|---|
| 1 | Read and parse FASTA | `read_fasta` | Home |
| 2 | IDs, descriptions, sequences | `read_fasta` | Home, 1 Sequences |
| 3 | Validate sequences | `validate` | 1 Sequences |
| 4 | Length and composition | `count_bases` | 2 Composition |
| 5 | GC and AT content | `gc_content`, `at_content` | 2 Composition |
| 6 | Complement / reverse complement | `complement`, `reverse_complement` | 3 Transform |
| 7 | Transcription to RNA | `transcribe` | 3 Transform |
| 8 | Translation to protein | `translate` | 3 Transform |
| 9 | Start and stop codons | `find_codons` | 4 Codons |
| 10 | Motif search | `find_motif` | 5 Motif search |
| 11 | Compare sequences | `similarity` | 6 Compare |
| 12 | Charts (composition, GC, AT, length) | `charts.py` | 2 Composition |
| 13 | Export CSV / report | `report_maker.py` | 7 Report |
