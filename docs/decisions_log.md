# Decisions Log

## 2026-10-13 — Data model
- Decision: One row per firm-per-network-observation (not one row per firm).
  "First connection" is derived in analysis, not at data entry.
- Rationale: A firm may appear in multiple networks at different dates;
  collapsing early loses information and hard-codes a definition we may revise.

## 2026-10-15 — IETF Source 1 complete
- Extracted 9 orgs from JvNCnet "new on-line members" section, Oct 1992 IMR.
- Parser challenges: page breaks (form feed \x0c), running footers, and
  "S. C. Johnson" matching the section-marker regex. Documented in code.
- Date handling: used reporting month from header; parenthetical override
  (e.g., Trenton "Sept. 1992") takes precedence over the header month.
- Open question: include non-firms (school district, training institutes)?
- Noted likely typo: "KMPG" -> "KPMG" (not altered in data; flagged in notes).

## 2026-10-16 — IETF Source 1 complete
- Extracted 9 orgs from the JvNCnet "new on-line members (fully operational
  October 1992)" section of the October 1992 Internet Monthly Report.
- Parser challenges solved: page breaks (form feed \x0c), running footers
  ("Cooper... [Page N]"), and company initials like "S. C. Johnson" falsely
  matching the section-marker regex. See code comments in clean_ietf.py.
- Date logic: default to the reporting month from the header; a parenthetical
  override (e.g., Trenton "Sept. 1992") takes precedence.
- Data model: kept rows faithful to source; interpretation added via notes.
- Flagged: "KMPG" likely a typo for "KPMG" (not altered in data).
- Open question for supervisors: should non-firms (school districts, training
  institutes) be included, or only private companies? Source lists them together.

## 2026-10-18 — UUCP coverage caveat (IMPORTANT)
- UUCP "first connection" = first appearance in AVAILABLE map snapshots,
  not verified true first connection.
- File coverage by year in encse/uucp-map is highly uneven:
  1987: 418 files, 1988: 1572, 1989: 2, 1990: 3, 1991: 317, 1992: 2389.
- Consequences:
  * 1989-1990 are effectively missing -> firms first connecting then are
    mis-dated to their next appearance (1991/1992), inflating those years.
  * Left-censoring: firms already on UUCP before the first map (Apr 1987)
    all collapse to 1987-04; their true first date is unknown.
- Implication: UUCP year distribution reflects SNAPSHOT AVAILABILITY as much
  as actual adoption. Treat UUCP dates as upper bounds / "observed by" dates.
- Open question for supervisors: acceptable to use "first observed in maps"
  as the measure, with this caveat? Or restrict to well-covered years only?

## 2026-10-18 — UUCP hand-review (25-row sample)
- Of 25 random firm records: ~15 clear companies, ~4 divisions/projects of
  real firms (TRW, Xerox, HP divisions), ~6 non-firms (a high school,
  placeholder text "Not Organized"/"Private use...", likely hobbyist BBSes).
- Estimated ~15-25% false-positive rate in the firm set.
- Added filters: school terms to ACADEMIC_RE; junk/placeholder JUNK_RE.
- Remaining limitations: BBSes hard to distinguish; divisions inflate counts
  and need parent-company consolidation (fuzzy matching) — future work.

## 2026-10-20 — Address-matching: shared-facility problem
- Found that address-based dedup was dominated by 2 huge groups (89 and 74
  members) at single addresses (e.g., 4000 Moorpark Ave, San Jose).
- These are shared UUCP gateways/commercial buildings, NOT duplicate firms
  (members were unrelated: Credence, Mellon Capital, Caere, XAOS, etc.).
- Fix: cap address-group size at 5; larger groups treated as shared facilities
  and excluded from address-duplicate matching.
- Impact: the dedup statistic before this fix (80.3%, CA) was dominated by
  these false groups and is not reliable; recomputed after capping.

## 2026-10-26 — Source 3 (NSFNET PRDB) integrated
- 16 firms from March 1992 T1 routing-additions table; parsed T1 only (T3 is
  migrations -> avoids double-counting).
- First international firms: Ascom Hasler (CHE), Dymaxion (CAN).
- event_type = routing_addition_announced (matches supervisors' example schema).
- Caveat: routing-DB addition != verified live connectivity or first access.
- Note: Intermetrics (x5) and Motorola (x4) appear as multiple networks — kept
  granular; dedup across NSFNET not yet run (optional next step).
- DOIM is a US Army facility (government) — minor non-firm false positive.

## 2026-10-26 — NSFNET expanded to full 1992-1994 series
- Bulk-downloaded NANOG monthly mbox archives (1992-1994), extracted 320
  "Additions to the NSFNET routing database" messages automatically.
- Found the T1 section switched formats mid-1992: early = table layout,
  later = labeled-block layout ("Network IP:/Location:/Country Code:").
  Parser now handles BOTH.
- 9,407 raw records -> deduped to earliest appearance per network+org.
- Now covers ~30 countries (France, Germany, UK, Australia, Japan, etc.) —
  major international expansion.
- Caveats: (1) weekly messages create redundancy (handled by earliest-appearance
  dedup); (2) includes T1->T3 migrations of already-connected nets — earliest-
  appearance dedup prevents double-dating; (3) routing-DB addition != verified
  live first connection; (4) a firm may hold many networks (kept granular).

## 2026-10-28 — Improved academic filter (international + Universal protection)
- Previous filter missed non-English universities (Universitaet, Universidad,
  Fachhochschule) and risked dropping "Universal*" firms.
- New regex matches real university terms (universit[y/aet/a/e], universidad,
  college(s), fachhochschule, hochschule, polytechnic, conservatoire) while
  protecting "Universal"/"Universe" company names.
- Verified: Universal Instruments/Electronics/Systems kept as firms;
  Universitaet Hannover, Universidad de Madrid, Maricopa Community Colleges excluded.
- Known limitation: a few typo'd English university names ("Univeristy",
  "Universuity") still slip through (~10-20 rows); accepted as negligible.

## 2026-11-05 — entity_type refinement
- Expanded government to catch NIH, CDC, cities/counties/states,
  "Department of [gov function]", federal judicial, national labs, etc.
- Key distinction preserved: "Department of X" (government) vs "X Department"
  (company, e.g., Pacific Bell Training Dept) -> the latter stays "firm".
- TRW Military/Defense divisions -> firm (company divisions, per supervisor).
- Verified 8 test cases pass. Known limitation: keyword-based; small/obscure
  government bodies and ambiguous names may still misclassify (~edge cases).

## 2026-11-05 — BITNET (BITEARN NODES) evaluated and EXCLUDED
- Located a BITEARN NODES snapshot (Dec 1988, ~2,700 nodes) embedded on a
  personal blog (icopiedyou.com).
- Excluded for now due to:
  (1) Uncertain provenance — personal site, not an authoritative archive;
      cannot verify completeness/integrity.
  (2) Date unreliable — single snapshot; every node collapses to 1988-12 as an
      upper bound, not a connection date (no timing resolution).
- Decision: integrity of the dataset outweighs one additional (shaky) source.
  May revisit if an authoritative, multi-snapshot BITNET source is found.

## 2026-11-07 — ARPANET/DDN integrated + entity_type caveat
- Added ARPANET/DDN directories (1974-1984, professor-provided transcriptions),
  extending timeline to 1974. 2,844 orgs via earliest-appearance across 7 snapshots.
- entity_type on ARPANET is noisier than other sources: many cryptic 1970s-80s
  military codes (AD/, AF-prefix, DARCOM, NOSC). Expanded military regex to catch
  named units + common prefixes; residual obscure codes may stay "firm".
- Recommendation: early-ARPANET "firm" subset should be spot-checked before use.
  Military retained and flagged (per supervisor).
- Date = earliest directory appearance, NOT verified first connection;
  transcribed from scans (some OCR artifacts).

## 2026-11-17 - Source roadmap — approved by supervisor
Approved (first four, in priority):
1. More IETF Monthly Reports (NEARnet/CERFnet/NorthWestNet)
2. HOSTS.TXT + Internet Numbers RFCs (ARPANET-era)
3. CSNET (industrial research labs; archival lead)
4. Harte Hanks / Aberdeen (broad U.S. panel; needs Baker Library access)

Ruled out: National ICT surveys (restricted microdata — too costly/not viable).

## 2026-11-17 — Bulk-sourced Internet Monthly Reports (1988-1996)
- Goal: expand IETF source beyond the single Oct 1992 report (Lukas priority #1).
- The IETF mail archive (mailarchive.ietf.org) is Cloudflare-blocked -> not
  scriptable. archive.org doesn't have the IMRs. ISI FTP is decommissioned (000).
- Found the accessible bulk archive via the Oct 1992 file's own text (ISI/FTP
  reference) -> rfc-editor museum redirect -> history.rfc-editor.org/imr/.
- Files named imr[YYMM].txt; bulk-downloaded 108 reports (1988-01 to 1996-12)
  with a curl loop. Verified real content (varying sizes), not HTML error pages.
- NOTE: also found csnet-transition-bulletin and RAREreports on history site
  (relevant to CSNET source, Lukas priority #3) for future use.
- Next: parse new-member sections across reports (multi-network, format varies
  by year/network) to extract high-confidence firms. NOT YET PARSED.

## 2026-11-17 — IETF Monthly Reports parsed + integrated
- Bulk-downloaded 108 IMRs (1988-96) from history.rfc-editor.org/imr/.
- Parsed new-member sections (JvNCnet, NEARnet, PREPnet, etc.); extractable
  member lists found mainly 1991-1994. Extracted 277 unique member-firms
  (up from 9). High confidence ("new/operational" statements).
- entity_type tags ~70 as school, ~200 as firm. Date = report month (filename).
- Limitation: precision favored over recall; page-break/wrap formatting misses
  some firms per list (accepted after iteration). No prose/address junk remains.

## 2026-11-27 — CSNET evaluated, no extractable member data
- CSNET was priority #3 (admitted industrial research labs).
- Only accessible primary source: CSNET Transition Bulletins at
  history.rfc-editor.org (csnet-transition-bulletin.n1.1). Only ONE real
  bulletin exists; others 404 (HTML pages).
- The bulletin is administrative (NSF->UCAR transition, ops moving to BBN);
  confirms "~100 members, academic + corporate research centers" but does NOT
  list them. No member directory found.
- Decision: CSNET not viable from accessible sources. Even a full member list
  would be ~100 mostly-academic orgs (small; won't materially grow dataset).
  Could revisit if an authoritative CSNET membership directory surfaces.

## 2026-12-06 — Harte Hanks / CI Technology integrated (scale source)
- Supervisor (via Nick Bloom) provided the CI Technology Database (Harte Hanks),
  a 72GB research archive. LICENSED (UC-Irvine/affiliate, non-commercial) —
  stored OUTSIDE the repo; raw + derived firm-level data gitignored.
- HH tracks IT *hardware* (PC/server counts, equipment inventory), not a direct
  "internet: yes/no" flag. Derived connectivity signal from equipment:
    strong = series=INTERNET (web servers) OR class=NET (WAN); broader = LAN.
  Per-firm adoption = earliest year with such equipment.
- Output: 64,785 US establishments with internet-adoption year, firm name,
  parent (entname), DUNS, zip, SIC. 1996-2007. Confidence tiers:
  high=11,023, medium=6,755, low(LAN)=47,007.
- Caveats: (1) left-censoring flagged (41,214 firms internet-active at panel
  entry; could be earlier). (2) 2007 format differs (1.9M rows, panel expansion)
  -> inflates 2007; flagged. (3) signal is equipment presence, not directory
  listing (different from early-adopter sources).
- OPEN DECISION (pending supervisor): integrate 64,785 into main table (would
  dominate, 5x current ~11,582) vs. keep as separate DUNS-linkable scale panel.
  Leaning separate-panel to preserve early-adopter dataset integrity.
- Only CODE committed (code/05_harte_hanks/); data/derived files gitignored.