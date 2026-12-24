# giant-family-tree

An interactive family tree app with 2,566 direct ancestors: a fan chart, records, a timeline, a map and a written history. Serve the folder with any web server, such as `python3 -m http.server`, and open it.

Living relatives are hidden. The raw Ancestry export, the full tree, the record scans and the biographies are not in this repository. Records and people link to WikiTree instead.

## Files

- `index.html`, `app.css`, `app.js`: the app
- `hamm-family-tree-poster.pdf`: print poster, 48 × 36 in, with the 688 ancestors from the Ancestry export
- `data/`: the people, places, record list and map outlines the app loads
- `content/`: the timeline stories and family history, written by hand
- `templates/`: the poster template
- `scripts/`: the code that built and checked the tree

## What the marks mean

- Matched: found in a second source, mostly WikiTree
- Added: from WikiTree, not in the Ancestry export
- Doubtful: the link looks wrong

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
python3 scripts/photos.py && python3 scripts/sel.py && python3 scripts/dl2.py   # record scans
python3 scripts/check2.py                               # second fact check: corrections from records
python3 scripts/geo.py && python3 scripts/clean.py      # map points, biographies
python3 scripts/mapdata.py <geojson dir> data/map.json    # Natural Earth outlines
python3 scripts/site.py <scan dir>                     # full private version, in private/site
python3 scripts/sara.py                                # Sara LaPointe’s mother’s family
python3 scripts/deep_fetch.py                        # medieval ancestors from WikiTree
python3 scripts/deep.py                              # sort them into certain, uncertain and too early to prove
python3 scripts/site.py --public                       # living people hidden, in data/
python3 scripts/publish.py                             # poster page
node scripts/poster.js                                 # poster (needs Playwright)
```

`fc.py`, `merge.py` and `q.py` hold notes and record numbers specific to this tree, so they need editing for another one. `key.py`, `sub.py`, `bio.py`, `s2.py`, `ln.py` and `royal.py` are one-off lookups.
