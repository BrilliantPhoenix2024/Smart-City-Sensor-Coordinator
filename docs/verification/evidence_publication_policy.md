# Evidence publication policy

**Approved:** 2026-12-28 by the user's explicit Phase 00 privacy-remediation
authorization. Governs Phase 00 and subsequent phases without changing scientific
requirements, acceptance criteria or the need for phase/action approval.

## Private originals + sanitized public evidence

Private originals are immutable raw observations, historical reports/manifests,
command arguments, stdout/stderr, failures, timestamps and actual results.
They reside outside the public Git repository in a locally access-restricted
archive. Its exact location, access identities, private mappings and custody
history are recorded **only privately**. Do not upload it, stage it, or destroy
the only remaining copy. Verify archive completeness and every original hash
before replacing a public candidate. Local custody is not third-party certification.

Public evidence is either an approved byte-identical public source or a separately
classified derivative. Historical derivatives retain evidence identifiers and
original integrity receipts, while the public redaction manifest records the
current derivative digest. A derivative is never described as unchanged raw
evidence. The original historical failures and corrections remain represented.

## Authorized transformations

Replace private path roots, profile/temp user names, hostnames, security/machine
identifiers and unnecessary processor descriptions. Preserve relative path
relationships, command operations/options, actual results and exit codes, test
counts, relevant timestamps, dependency versions and scientific conclusions.
Retain non-sensitive OS/Python/architecture information needed for reproducibility.
Project-author attribution and the approved public GitHub repository identity
remain intentional publication content; private account names are not implied
by that attribution. No private academic or third-party source is added.

| Placeholder | Meaning |
|---|---|
| `<REPOSITORY_ROOT>` | Checkout root; identical bindings across related events |
| `<WORKSPACE_ROOT>` | Repository's parent workspace |
| `<USER_HOME>` | Private profile root, not an actual published account |
| `<TEMP_ROOT>` | Private temporary-file root |
| `<VENV_ROOT>` | A designated venv when used; otherwise preserve its relative path under repository root |
| `<PRIVATE_ARCHIVE>` | Private custody location, never the actual address |
| `<PYTHON_BASE>` | Installed interpreter base, including hosted tool-cache locations |
| `<HOST_IDENTIFIER>` / `<MACHINE_DETAIL>` | Removed unnecessary identifying detail |

Placeholders are symbolic, not executable paths or invented replacement
measurements. The target-absence and subsequent venv-creation records retain the
same symbolic target and their actual ordering/timestamps/outcomes. Exact original
bindings are privately retained and hash-verified. Public review supports this
relationship; independent inspection of literal private bytes requires authorized
access to private custody. Qualify claims or perform an authorized privacy-safe
verification if a necessary meaning cannot survive redaction.

## Provenance and manifests

`evidence/public/private_archive_receipt.json` is the non-sensitive archive
verification receipt. `evidence/public/redaction_manifest.json` maps each original
identifier/digest to its public identifier, categories, transformation description,
meaning assessment and current SHA-256. It contains no sensitive bindings.

Historical manifest digest fields identify **original bytes**, not the sanitized
files now at the same relative identifiers. Their added publication classification
states that scope explicitly. Do not recalculate them and present the new values
as old measurements. The original manifests remain privately immutable.

`evidence/public/candidate_manifest.json` alone covers the current public candidate,
including new tools/policy/reports and the redaction manifest. It excludes only
itself to avoid self-reference. Ignored runtime/temporary/private files are outside
the candidate, not silently missing public evidence. The redaction manifest covers
the original 214-source snapshot; new authorized public sources are separately
identified by the complete candidate inventory. Changing source bytes requires
refreshing the applicable public digests, never overwriting private originals.

## Future evidence generation

The standard-library helpers in `scripts/evidence_privacy.py` preserve raw command
records before writing public derivatives. Local work sets
`SMART_CITY_PRIVATE_EVIDENCE_ROOT` privately to the approved archive; this variable's
value must not appear in public documentation/configuration. Without that setting,
the helper creates a private temporary directory outside the checkout; such
ephemeral custody must be transferred to approved durable private storage before
claiming durable scientific-evidence closure. Never upload that runtime directory.
Hosted CI runs contain no local private archive and must not receive private
source material; job-local raw captures are not uploaded as public artifacts.

Python 3.13 `os.mkdir(mode=0o700)` provides owner/admin restrictions on Windows and
standard owner restrictions on POSIX; the actual local archive additionally has
an independently inspected protected DACL. This behaviour was checked against
the [official Python 3.13 documentation](https://docs.python.org/3.13/library/os.html#os.mkdir).
Review actual permissions, not just a success message. Archive generation errors
must prevent public publication. JSON and XML evidence remain separately classified;
public XML has a publication receipt and privately retained original bytes.

## Reusable privacy and integrity gate

```powershell
python scripts/evidence_privacy.py
python scripts/evidence_privacy.py --verify-manifests
python scripts/evidence_privacy.py --staged --verify-manifests
```

The first scans all Git-eligible working files, including Markdown, JSON, XML,
text/log and manifest contents. The second additionally checks candidate completeness
and actual public/derivative hashes. The third reads **index blobs**, so worktree
screening cannot substitute for staged verification. Reject venv/cache/build files,
private absolute/profile/archive paths, common credential shapes and host/security
identifiers. Non-UTF-8/binary material requires explicit contextual review; do not
silently allow it. Run the existing text/link, test/lint/dependency, lock, whitespace
and static CI checks as separate gates.

## Format-aware revision — 2026-12-28

The user explicitly authorized correcting XML sanitization and lossless meaningful
whitespace representation after the staged gate and semantic checks found a real
defect. The prior unrestricted substitution in serialized XML inserted unescaped
placeholders. Preserve those failed/superseded public derivatives privately; do
not describe them as valid XML or silently replace their historical digests.

XML is now parsed before transformation. The standard-library DOM retains
namespace/prefix bindings, element/attribute order, comments and processing
instructions; only scalar data is sanitized. Serialization escapes attributes and
text exactly once and uses numeric references for meaningful line-end spaces/tabs.
Reparsing must reproduce the transformed logical signature, including attributes,
ordering and character data. CDATA lexical boundaries may become escaped text;
the logical character data is retained. Reject DTD/entity declarations before
parsing, bound input size/depth and refuse unsupported content rather than discard
it. Meaningful comment/PI whitespace requiring another carrier is rejected for
explicit review. No external entity is resolved.

Historical `.md.txt` snapshots use a JSON carrier with
`_representation: lossless_sanitized_text_v1`. Decoding its `content` field
reconstructs the already-sanitized logical snapshot exactly, including Markdown
hard breaks, code indentation, command output and EOF whitespace. The carrier
must reject private data before encoding. It is not encoding private raw evidence
for publication. The active acceptance document's extra EOF blank line is cosmetic;
its criterion wording is unchanged. No Git whitespace rule/configuration is weakened.

All public XML, JSON and text carriers are format-validated in working and actual
staged-byte gates. Active Markdown remains readable Markdown with local links
checked; no CSV evidence currently exists. Public original/previous/corrected
digests and per-format validation are in `evidence/public/format_remediation.json`
and the redaction manifest. Original raw and previous derivative bytes remain
private. See the [official DOM documentation](https://docs.python.org/3.13/library/xml.dom.minidom.html)
and [XML security notes](https://docs.python.org/3.13/library/xml.html#xml-security).

## Detection limits and review

Pattern screening cannot detect all secrets, contextual personal information,
private academic rights or steganographic/binary data. A PASS is bounded evidence,
not a guarantee. Review candidate content, authorship/rights and all staged paths.
Do not print matched secrets in findings. Report relative paths/categories only.
Synthetic scanner tests assemble fixtures without publishing actual private values.
A scanner's own detection expression must not be mistaken for an actual path;
resolve such false positives narrowly without exempting whole evidence files.
No blanket evidence-directory exclusions are allowed.

Stop on unexplained findings or checksum changes; retain originals, report the
blocker and obtain explicit remediation approval. Re-run gates after authorized
changes. No privacy policy permits new FSM semantics, dependencies, application
logic, Git actions or phase progression beyond the user's separate authorizations.
