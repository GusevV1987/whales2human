# Refresh the local evidence index

[Open the offline page](../evidence-map.html). [Read its coverage table](../coverage.csv). The thirteen contributions and the timing comment on [PR 64](https://github.com/DenisSergeevitch/whales2human/pull/64#issuecomment-7891342526) are public. Each refresh captures the queue at the displayed UTC time. Open a proposal link for its latest status.

## What it measures

A submission appears once by GitHub PR number, including drafts and closed entries. An issue can interrupt the sequence of numbers. The source filters count a citation when a dated use-log row on that submission's head links to its own PR in the owner column. Shared source headings alone add no usage. The filter reads identifiers from the use description, then checks those source sections for distinctive DOI, repository and checksum references to catch common aliases. It ignores ordinary fenced examples. Some use-log rows cite background only. A failed download, an unfamiliar Markdown layout, or an ambiguous ID can hide or misclassify a source. Inspect the specific file at the recorded head before relying on a match.

A source used by 100 submissions could still supply a single recording. Different deposits can also refer to the same recording. The family labels are a way to find possible overlap. They cannot establish a new encounter, independent caller assignment, validity or agreement between researchers.

The source and state counts update when rebuilt. The thirteen contributions, examples, group definitions and local research summaries are curated and must be reconsidered when the underlying analysis changes. The detailed notes explain the assumptions. The graph of the first calls is a timing illustration. No recorded media, frames, source text, credentials or private messages are embedded in the page. It contains an Inter font subset and the [SIL Open Font License](ui/font-license.txt).

## Manual commands

Use GitHub CLI authenticated for read-only access to the public repository, curl and Python 3.11 or later. Run from the checkout root. Set CACHE to a writable, private directory outside the checkout and OUT to a separate directory for the two rendered files. Keep these variables quoted. There is no scheduler, publication or background process.

```sh
SNAP=$(bash research-notes/map/fetch.sh "$CACHE")
python3 -I research-notes/map/ledgers.py "$SNAP"
python3 -I research-notes/map/build.py "$SNAP" "$OUT"
python3 -I research-notes/map/test_map.py
```

The first command retrieves the full public PR list in order of creation. It records each head, title, status and public PR text in a dated snapshot under CACHE. It rejects repeated PR numbers. Pages can change between requests. The next command fetches only the Markdown ledger at each pinned head from raw.githubusercontent.com and caches it by commit. A cache can be reused. Never execute contributor code. The build reads these files offline. The HTML shows the snapshot hash under “How to read these counts”. The CSV lists each PR URL, state, exact head, citation groups, matching row count, source keys and ledger digest. No untrusted titles are passed to the CSV.

The first two commands may be omitted when replaying from an existing snapshot and its ledgers. An unresolved ledger is labeled as unavailable. Compare the number of retrieved credits with the PR count before interpreting any changes. The [public source-check tool](https://github.com/DenisSergeevitch/whales2human/pull/109) audits heading and hash collisions separately on a fixed, older 99-PR sample.

For browser verification, use an environment with the Python Playwright library and a locally installed Chrome or Chromium. CHROME_BIN can point to the browser executable. With OUT set to the build directory, the following checks use no remote service and write previews only under CACHE.

```sh
python3 -I research-notes/map/ui/check.py "$OUT" "$CACHE/screens"
```

The checks cover four light/dark and mobile/desktop layouts, keyboard focus, the score and timing controls, results count, combined filtering, reset, missing matches, horizontal overflow and unexpected requests. The public links navigate only on a click.

## Avoiding indirect citations

A use row must carry the current proposal number in the owner
column. A dated prose credit with the same owner and link format
is also accepted. We match the source IDs on that row, distinctive
references and the opening credit paragraph of each cited source.
A reference to another ID later in that paragraph or under the
source's usage history cannot add that ID to the current proposal.
For older names of the retagged file we check its filename, digest
or DOI inside the relevant entry. An alias still does not show
which recording dates a project actually used.

A manual audit on 455 heads caught a problem with following
references across the whole source section. For example, a related
spectral study mentioned in the retagged file's history had been
counted on submissions that never cited it. We now check that a
mention of S58B in another source's notes does not create a new
citation, and that the statement about using no BOMBYX audio in
[PR 450](https://github.com/DenisSergeevitch/whales2human/pull/450)
does not add that clip. The S28V group combines material including
Watkins, while S344J and S344L concern the Gulf trio. These are
archive links, not individual recording matches. Narrative context,
unusual credit formats and new IDs can still yield false positives
or misses.

## Which submissions need another read?

Keep the earlier CSV and build the next one in a separate
output directory. The comparison takes two files in time order.
Run the first command without arguments to check the parser and
fixed-commit guards.

```sh
python3 -I research-notes/map/changes.py
python3 -I research-notes/map/changes.py research-notes/coverage.csv "$OUT/coverage.csv" > "$OUT/changes.json"
```

Open `events` for each new number, changed head, status change,
or difference in the mapped sources. A single submission may
count in several columns. The script rejects missing older PRs,
noncanonical links, duplicate numbers and differing nonempty
ledger hashes at the same commit. It records a newly inaccessible
ledger as a gap. For instance, closed PR 484 did not supply a
repository at the 21 December snapshot. An unseen key only means
the previous index lacked that spelling. Read the source credit
and check dates, encounters and file identities before calling a
sample independent. Comment-only edits and changes to title or
body without a new head or status can escape this comparison.
