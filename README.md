# giant-family-tree

A zoomable family tree of 2,375 direct ancestors, drawn as a real tree. Open `index.html` in a browser.

Living relatives are hidden. The raw Ancestry export and the full tree are not in this repository.

## Files

- `index.html`: the interactive tree, in one file
- `hamm-family-tree-poster.pdf`: print poster, 48 × 36 in, with the 688 ancestors from the Ancestry export
- `data/tree.json`: the data behind the page
- `templates/`: page and poster templates
- `scripts/`: the code that built and checked the tree

## What the marks mean

- ✓ matched in a second source, mostly WikiTree
- ＋ added from WikiTree, not in the Ancestry export
- Grey and dashed: a doubtful link

A match means another family tree or a published source agrees. Original parish and civil records were not checked.

## Rebuilding

Run from the repository root. Working files go in `work/`, which git ignores.

```sh
python3 scripts/p.py private/tree.txt 'First /Last/'   # read the GEDCOM export
python3 scripts/build.py                               # direct ancestors
python3 scripts/wt.py && python3 scripts/score.py && python3 scripts/par.py   # match against WikiTree
python3 scripts/fc.py                                  # fact-check notes
python3 scripts/ext.py && python3 scripts/ext2.py      # further ancestors
python3 scripts/r2.py && python3 scripts/r3.py         # second matching round
python3 scripts/merge.py                               # add them to the tree
python3 scripts/publish.py                             # hide living people, write the page
node scripts/poster.js                                 # poster (needs Playwright)
```

`fc.py`, `merge.py` and `q.py` hold notes and record numbers specific to this tree, so they need editing for another one. `key.py`, `sub.py`, `bio.py`, `s2.py`, `ln.py` and `royal.py` are one-off lookups.
