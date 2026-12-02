# Adding content to MS3L.io

Page content lives in `_data/*.yml`. The templates only loop over that data, so
adding a person, a paper or a news item almost never means touching `.md` or
`.html`. This file records the conventions the data already follows, so a new
entry lands consistent with the ones around it.

Before publishing:

```bash
python scripts/validate_site.py     # YAML syntax and required fields
.\scripts\dev-up.ps1                # local preview at http://localhost:4000/
```

`docs/`, `scripts/`, `README.md` and `certs/` are excluded from the build in
`_config.yml`, so nothing in this folder reaches the live site.

## Order matters: file order is display order

No template sorts anything. Whatever order the entries sit in the file is the
order they render. These are all **newest first**, so new entries go at the
**top**:

- `_data/news.yml`
- `_data/publications.yml`
- `_data/patents.yml`
- `lab.recognitions.items`
- `lab.invited_talks.items`

In `patents.yml`, a patent family registered in several countries is a single
entry rather than one entry per country. The entry describes the Korean
registration; every other jurisdiction goes in a `foreign` list:

```yaml
- title: Method for continuous recovering styrene monomer from waste polystyrene
  inventors: ...
  country: KR
  registration: Korean Patent Registration Number 10-2551161
  pct: PCT/KR2023/005183
  foreign:
    - country: JP
      registration: Japanese Patent Registration Number 7899343
      date: 2026-07-24
  date: 2023-06-29
```

Countries are WIPO ST.3 codes - `KR`, `US`, `CN`, `JP` - so the meta line reads
the same way whichever office granted. The template builds that line by
appending each `foreign` country to the entry's own, so there is no combined
country string to keep in step with the registrations underneath it.

The entry's `date` is the Korean registration, which fixes its position in the
file; a foreign registration granted years later does not move it up. Each
`foreign` entry carries its own `date`, and that is where a foreign grant date
belongs - it has nowhere else to go.

Add a foreign registration by adding to the list, not by inventing a field. The
old shape was one hardcoded `us_patent` / `china_patent` field per country with
a matching block in `patents.md`, and a field added without its block sat in the
data displaying nothing, with no error to notice.

## Members (`_data/members.yml`)

### `role_group` must match exactly

`members.md` selects each section by string:

| Section | Selector |
| --- | --- |
| Postdoctoral Researchers | `role_group == "Postdoctoral Researcher"` |
| Internship Master Researchers | `role_group == "Internship Master Researcher"` |
| Students | `role_group` **contains** `"Student"` |

A typo here does not error — the person silently renders nowhere. The principal
investigator uses `Principal Investigator` and has his own page rather than a
card on `/members`.

### Field conventions

| Field | Convention | Example |
| --- | --- | --- |
| `degree` | `<degree>, <university>` | `Ph.D., KAIST` / `M.S., Yonsei University` |
| `degree` (in progress) | degree only, no university | `Ph.D. Program` |
| `period` | month-level, `YYYY.MM - present` | `2025.03 - present` |
| `position` | role with the same period in parentheses | `Postdoctoral Researcher (2025.03 - present)` |
| `affiliation` | pipe-separated; a current program and its co-supervisor belong here | `UST \| UST-KOICA Program \| Co-supervised with Prof. Young Kyu Hwang` |
| `image_url` | optional — the photo area only renders when present; a WebP under `assets/images/members/` | |
| `orcid` | optional — the bare id, only once the record on orcid.org is confirmed to be theirs (works list or affiliation) | `0000-0003-2012-9904` |
| `scholar` | optional — the `user=` value of the Google Scholar profile URL | `yDPiJpYAAAAJ` |

`orcid` and `scholar` render as chips under the contact line
(`_includes/profile-links.html`), on the member card and on the PI page. The
PI's also feed the structured data in `_layouts/default.html`.

### Highlights (`achievements`)

Renders as the collapsed **Highlights** disclosure on the card. Every line ends
with a year, so entries are comparable within a card and against the
Publications and Patents pages.

| Kind | Format | Example |
| --- | --- | --- |
| Paper | `<Venue> (<First author\|Co-author>, <year>)` | `Chemical Engineering Journal (First author, 2025)` |
| Patent | count word + year(s), no subject matter | `One Korean registered patent (2026)` / `Two Korean registered patents (2024, 2025)` |
| Award / press | year inside the existing parenthesis | `Best oral presentation award (MSK Fall 2025)` |

Patents deliberately do not say what the patent covers: papers are listed as
venue plus author role without titles, so a topic on the patent line alone
would be the odd one out.

Take years from the repo rather than memory — `publications.yml` (`year`),
`patents.yml` (`date`), `news.yml` (`date`). Author roles should match the
`authors` string on the publication.

A venue containing a colon has to be quoted, or YAML reads it as a mapping:

```yaml
- "Applied Catalysis B: Environment and Energy (Co-author, 2026)"
```

### Gotcha: the name highlighter has its own list

`_includes/highlight-members.html` bolds lab members inside author and inventor
lists on the Publications and Patents pages. It uses a **hardcoded** alias list,
**not** the `aliases` field in `members.yml`. Adding a member means editing both,
otherwise their name renders unbolded. Include every spelling that appears in
the paper and patent data — several members are published under two
transliterations (`Kholmizaeva` / `Kholmirzaeva`).

## Alumni (`_data/alumni.yml`)

The file header states the rule: completed degrees supervised in MS3L. Someone
who stays on in the lab keeps a `members.yml` entry as well, and `now` records
where they are today.

- **Co-supervision goes on the alumni `institution` line**, as
  `Korea University | Co-supervised with Prof. Gwang Ho Song`. It is a fact about
  the degree, not about a present role, so it does not belong on a current
  member card or in a news entry.
- **When someone actually leaves**: delete the `members.yml` entry and update
  `now`. Highlights do not move across. The alumni card is deliberately lighter
  than a member card — a completed record, not a roster entry — and their papers
  and patents already live permanently on their own pages.

## News (`_data/news.yml`)

A curated milestone log, not a feed that has to stay current. The bar is a
**dated event worth announcing**: graduation, award, press coverage, a large
grant, a new member, a pilot milestone. Roughly four to eight a year keeps the
home page fresh without creating an obligation to post.

- The home page panel takes the **newest three** automatically
  (`index.md`, `limit: 3`). There is no featured flag for news — date order is
  the only control. `publications.yml` does have `featured: true`, if news ever
  needs the same treatment.
- `image` and `image_alt` are optional. Without an image the card switches to
  full width on its own, via `news-card-text-only` in `news.md`.
- With an image, give `image_width` and `image_height` (the file's pixel size).
  On a phone the card stacks and the picture sets its own height, so without
  them the text jumps down when the file arrives.
- `note` is the italic closing line. Keep it to what is actually news.
- HTML is allowed in `title`, `summary` and `note` — write `MS<sup>3</sup>L`.

## Publications (`_data/publications.yml`)

`featured: true` drives the Featured sections on both the home page and
`/publications`. Six entries carry it today; it is a deliberate selection, not
"most recent".

### Fields

| Field | Shown | Notes |
| --- | --- | --- |
| `venue`, `year`, `doi`, `url` | every entry | the DOI is the link; `url` is the resolver form of it |
| `authors` | every entry | one string, `First Last` names separated by `, `, with `*` for corresponding and `†` for equal contribution glued to the name. The Cite button builds its BibTeX from this string, so keep that shape. |
| `volume`, `pages` | the meta line, after the venue | `pages` takes a range (`594-605`, rendered with an en dash) or an article number (`184600`, `e202502180`). Take both from Crossref (`https://api.crossref.org/works/<doi>`), not from a pre-proof. A book chapter has neither. |
| `summary` | featured entries only | two or three sentences on what the paper shows; it fills the carousel on `/publications` and, cut to three lines, the home page cards |
| `image`, `image_alt` | featured entries only | the carousel's key figure: the paper's TOC graphic where one exists, otherwise its first figure cropped to the part that tells the story. JPEG, 1200 px wide at most, under `assets/images/publications/`. The alt text says what the figure depicts, not "graphical abstract". |
| `thumbnail` | featured entries only | the same figure at 360 px wide, under `assets/images/publications/thumbs/`, for the strip of small cards under the carousel; falls back to `image` when absent, at the cost of loading the full file six times |

The carousel is one slide per featured entry, in file order, so the first
featured entry in the file is the one a visitor sees on opening the section.

The list has a text-and-year filter and a **Cite** disclosure per entry; both
are automatic. Cite appears only on entries with a `doi`, and its BibTeX is
assembled in `publications.md` from `authors`, `title`, `venue`, `year`,
`volume`, `pages` and `doi` — nothing to write by hand, but a typo in those
fields ends up in someone's bibliography.

## Images

Content images — news, research figures, member photos, publication figures
and their thumbnails — are WebP. Convert with
`python scripts/to_webp.py <file>` (writes the `.webp` beside the original,
flattens transparency onto white, caps the width at 1280 px) and commit only
the `.webp`. Logos and the share image stay PNG; the share image,
`assets/images/logo/ms3l-og.png`, is generated by `scripts/make_og_image.py`
and is what every page offers to KakaoTalk, LinkedIn and Slack.

## Page descriptions (front matter)

Every page carries a `description:` in its front matter — one sentence, under
about 160 characters, on what the page holds. It becomes the meta description
and the share-card text for that page; a page without one falls back to the
site line, which is fine for a stub and wrong for anything else.

## Page lead lines (`_data/lab.yml`)

Each page's `lead` is one line about the content itself — never about the state
of the website. Lines like "migrated from the original Google homepage" or
"profiles can be added as the roster is finalized" describe the build rather
than the lab, and go stale silently.

## CSS: keep breakpoint overrides after the base rule

`assets/css/style.css` is long enough that cascade order bites. A media query
adds no specificity, so a stacking rule written in the shared 720px block above
a two-column base rule declared later **silently loses**. This shipped once:
the members roster stayed two cards wide on a phone, breaking names mid-word and
overflowing the viewport.

The `.member-grid` / `.alumni-grid` overrides therefore sit at the bottom of the
file, after both definitions. Put new responsive overrides after the rule they
are meant to beat, and check the computed `grid-template-columns` at a narrow
width rather than reading the cascade.

The same trap catches JS-applied classes, and it bit a second time. The scroll
reveal's `.reveal` / `.reveal.is-visible` rules live near the end of the file
and were left on the element permanently, so they outranked `.card-link`'s
`transform` and `transition` - identical specificity, later wins - and the card
hover lift never fired at all. The fix was to stop the classes outliving the
animation rather than to fight the cascade; see
[the performance notes](performance-notes.md).

The lesson both times: a rule that loses here loses *silently*. Check the
computed value on the element, at the viewport and pointer type you care about,
rather than reading down the stylesheet.

## CSS: rules outlive the markup that used them

A redesign that removes markup leaves its rules behind, and nothing complains.
By 2026-09-15 the stylesheet carried 583 lines - about a fifth of it - that no
page could reach: the hero acrostic column, an old hero card, a metrics strip, a
logo strip, a CTA panel, the modal layout that predated `.content-modal`, and
the news link list and figure Enlarge button the September redesign replaced.

`python scripts/find_dead_css.py` lists selectors no template can produce. It
reads class attributes, and also the classes the layout's JS adds at runtime -
`reveal`, `is-visible`, `modal-open` appear in no class attribute and deleting
their rules would break the animation with nothing to show for it in the diff.

Two things to know before deleting what it prints.

**Parse the stylesheet, do not scan it.** The comments in this file contain
braces and selector-like fragments. A regex scanner reads those as rules: a
first attempt at this proposed removing 1248 lines including `@media (hover:
hover)` and `.research-figure-stage`, both live. The script uses `tinycss2`, and
a serialize-without-changes pass should return the file byte for byte before you
trust anything it says.

**Then prove the deletion changed nothing.** Save the live pages, inline the old
stylesheet into one copy and the new one into another, render both and compare
every element's box and computed style. Removing the 583 lines was checked this
way across ten pages and 1810 elements, and matched exactly - except the hero
particles, which sit at whatever point their animation had reached, and which
matched too once `prefers-reduced-motion: reduce` was emulated. Without that
comparison the only evidence is that the pages still look about right, which is
not evidence.
