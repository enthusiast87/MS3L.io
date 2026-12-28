# Adding content to MS3L.io

Page content lives in `_data/*.yml`. The templates only loop over that data, so
adding a person, a paper or a news item almost never means touching `.md` or
`.html`. This file records the conventions the data already follows, so a new
entry lands consistent with the ones around it.

The site is bilingual: every page exists in English and, under `/ko/`, in
Korean, reading the same data files. **Both languages are edited together** -
a new entry carries its Korean fields in the same commit. [How that works](#korean-pages-ko-and-the-_ko-fields)
is the first section below, because it touches every other one.

Before publishing:

```bash
python scripts/validate_site.py     # YAML syntax, required fields, and the Korean twins (scripts/check_ko.py)
.\scripts\dev-up.ps1                # local preview at http://localhost:4000/
```

`docs/`, `scripts/`, `README.md` and `certs/` are excluded from the build in
`_config.yml`, so nothing in this folder reaches the live site.

## Korean pages (`/ko/`) and the `_ko` fields

Every English page `x.md` has a twin `ko/x.md`, published at `/ko/x.html`. Both
are three-line wrappers; the page body lives once, in `_includes/pages/x.html`,
and reads the page's language from the front matter:

```yaml
---
layout: default
lang: ko            # the only difference from x.md, besides title and description
title: 연구 분야
description: "MS3L의 연구 분야: ..."
---
{% include pages/research.html %}
```

`_includes/language.html`, included first by every page body and by the
layout, turns `page.lang` into the variables the templates use:

| Variable | English page | Korean page | Use |
| --- | --- | --- | --- |
| `lang` | `en` | `ko` | `<html lang>`, hreflang, `lang=` attributes |
| `ui` | `site.data.ui.en` | `site.data.ui.ko` | interface strings, see below |
| `lang_prefix` | `` | `/ko` | every internal link: `{{ '/research' \| prepend: lang_prefix \| relative_url }}` |
| `sfx` | `` | `_ko` | suffix of the content field for this language |
| `k_title`, `k_summary`, `k_lead`, ... | `title` | `title_ko` | the field name to read |
| `content_lang` | `` | ` lang="en"` | on an element whose text stays English on the Korean page (paper cards, talks), so screen readers do not read English with Korean rules |

A translated field is read as `{{ item[k_title] | default: item.title }}`, and
a translated list as `{% assign k = 'focus' | append: sfx %}{% assign focus = scale[k] | default: scale.focus %}`.
The layout computes the other language's URL from `page.url` (`/x.html` <->
`/ko/x.html`, `/` <-> `/ko/`) for the EN/KO switch in the header and the
`hreflang` pair in `<head>`, so a page only exists in both languages if both
files exist - `scripts/check_ko.py` checks that too.

### Content: `<field>_ko` directly under `<field>`

Korean content is not in a separate file. Each translatable field has a twin
with the `_ko` suffix on the line after it, in the same entry:

```yaml
- date: 2026-08-31
  title: Master's degrees completed by Suyeon Park and Yourim Noh.
  title_ko: 박수연, 노유림 석사 학위 취득.
  summary: Congratulations to Suyeon Park, who earned ...
  summary_ko: 연세대학교 화공생명공학과에서 석사 학위를 받은 박수연, ...
  note: Both continue with the lab as Internship Master Researchers from September 2026.
  note_ko: 두 사람은 2026년 9월부터 석사 인턴연구원으로 연구실에서 연구를 이어갑니다.
```

A list field gets a list twin with the **same number of items**, placed after
the English list (`focus` / `focus_ko`, `overview` / `overview_ko`,
`achievements` / `achievements_ko`). Nested entries carry their own twins
(`links[].label_ko` in news, `career[].affiliation_ko` for the PI). Patents take
`title_ko` from the registered Korean title (발명의 명칭) as it appears on
KIPRIS or Google Patents, not a translation; four entries carry a
`# provisional translation` comment where the registered title had not been
published yet.

What stays English on the Korean site, by decision: paper titles, authors and
venues (Publications, the Selected papers in each theme, the Highlights lines
that name a journal), the invited talks, patent inventors, registration and
project numbers, periods written as `2025.03 - present` get a `period_ko`
(`2025.03 - 현재`) but dates stay numeric. An international member keeps the
Latin spelling of their name: `name_ko` is optional and the card falls back to
`name`. The unpublished Six separations diagrams have English labels inside the
SVG; their `title_ko`, `summary_ko` and `alt_ko` exist, the drawings do not.

### Interface strings: `_data/ui.yml`

Words the templates used to carry themselves - navigation labels, section
headings, `Related`, `Upcoming`, date formats - live in `_data/ui.yml` under `en:`
and `ko:`, with identical keys, and templates read them as `{{ ui.core_topics }}`.
A new heading in a template means a new key in **both** blocks; the English
value is what the English page showed before. Two conventions inside the
values: `%s` is replaced in the template (`{{ ui.open_details_aria | replace: '%s', item_title }}`),
and `%d` in `pub_count_all` / `pub_count_some` is filled by the layout script.
The `roles` map translates `role_group` values from `members.yml`, so a new
`role_group` needs an entry there as well as a section on the members page.
`date_long` and `date_month` are Ruby `strftime` formats; `%-d` and `%-m` drop
the leading zero, which is what `2026년 11월 1일` needs.

### The fallback, and why a check exists

A Korean page never shows a hole: where `title_ko` is missing it renders
`title`, in English. That is deliberate - a half-translated entry is better
than a blank card - but it is also silent, so `scripts/check_ko.py` lists
every required field without a twin, every `ui.yml` key missing from `ko`, and
every page without its pair, and exits non-zero. It runs in
`.github/workflows/pages.yml` before the Jekyll build, so **a push to `main`
with a missing Korean field does not deploy**; `python scripts/validate_site.py`
runs it locally first (it needs `pip install pyyaml`). The required fields are
the lists at the top of `check_ko.py` - a new translatable field in a template
goes there too, otherwise nothing guards it.

### Adding a page

Create `x.md` and `ko/x.md` as wrappers (see above), put the body in
`_includes/pages/x.html` starting with `{% include language.html %}`, write
links with `lang_prefix`, headings through `ui`, data through the `k_*` keys,
and add the navigation entry to `_layouts/default.html` with its label in both
`ui.nav` blocks. `check_ko.py` fails until `ko/x.md` exists with `lang: ko` and
a `description`.

### Rendering without Ruby

`python scripts/render_pages.py . _site/replica index.md ko/index.md ...`
renders pages with python-liquid (`pip install python-liquid pyyaml`) using the
real layout, includes and data, so a change can be checked by diffing the
output before and after. It is a replica, not Jekyll - the docstring lists what
it does not do - but it is how the Korean pages and the unchanged English ones
were verified before this was pushed. The real build is the Actions log.

### Register

The Korean copy is written in the register of a government research
institute's lab page: declarative `-합니다` sentences in leads and summaries,
noun phrases for titles and chips, no honorific inflation. Technical terms
follow KRICT usage: 분리막 (membrane), 바이폴라막 전기투석 (bipolar membrane
electrodialysis), 확산투석 (diffusion dialysis), 유기용매 나노여과 (organic
solvent nanofiltration), 막증류 (membrane distillation), 압력지연삼투 (pressure
retarded osmosis), 플랫폼 화학물질 (platform chemicals), 바이오리파이너리,
스케일업, 기술이전. Journal names, programme names (STS forum, UST-KOICA) and
company names with no settled Korean form (Evonik Industries) stay in Latin
script; 롯데케미칼, 삼성SDI, LG화학, 현대자동차 are written in Korean.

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
| `orcid` | optional — the bare id, only once the record on orcid.org is confirmed to be theirs (works list or affiliation). Students and postdocs only with their consent; today only the PI carries it | `0000-0003-2012-9904` |
| `scholar` | optional — the `user=` value of the Google Scholar profile URL | `yDPiJpYAAAAJ` |

`orcid` and `scholar` render as chips under the contact line
(`_includes/profile-links.html`), on the member card and on the PI page. The
PI's also feed the structured data in `_layouts/default.html`.

`position`, `affiliation`, `degree`, `period`, `research` and `achievements`
each take a `_ko` twin; `name_ko` is optional (see the Korean section). The
`role_group` label is translated through `roles` in `_data/ui.yml`, so a new
role_group value needs an entry there in both languages.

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
- `title_ko`, `summary_ko`, `note_ko`, `image_alt_ko` and a `label_ko` per link
  are required; the Korean news page and the home panel read them.

## Publications (`_data/publications.yml`)

`featured: true` drives the Featured sections on both the home page and
`/publications`. Six entries carry it today; it is a deliberate selection, not
"most recent".

### Fields

| Field | Shown | Notes |
| --- | --- | --- |
| `venue`, `year`, `doi`, `url` | every entry | the DOI is the link; `url` is the resolver form of it |
| `authors` | every entry | one string, `First Last` names separated by `, `, with `*` for corresponding and `†` for equal contribution glued to the name |
| `volume`, `pages` | the meta line, after the venue | `pages` takes a range (`594-605`, rendered with an en dash) or an article number (`184600`, `e202502180`). Take both from Crossref (`https://api.crossref.org/works/<doi>`), not from a pre-proof. A book chapter has neither. |
| `summary` | featured entries only | two or three sentences on what the paper shows; it fills the carousel on `/publications` and, cut to three lines, the home page cards |
| `image`, `image_alt` | featured entries only | the carousel's key figure: the paper's TOC graphic where one exists, otherwise its first figure cropped to the part that tells the story. JPEG, 1200 px wide at most, under `assets/images/publications/`. The alt text says what the figure depicts, not "graphical abstract". |
| `thumbnail` | featured entries only | the same figure at 360 px wide, under `assets/images/publications/thumbs/`, for the strip of small cards under the carousel; falls back to `image` when absent, at the cost of loading the full file six times |

The carousel is one slide per featured entry, in file order, so the first
featured entry in the file is the one a visitor sees on opening the section.

The list has a text-and-year filter; it reads the rendered title, venue and
author lines, so there is nothing to maintain for it.

## Research illustrations (`_data/research.yml`)

The home and research cards share `card_image`, a 1200 × 800 WebP, and
`card_image_alt` / `card_image_alt_ko`. Keep the full 3:2 illustration in view
so that the labels and return paths remain visible. The AI disclosure below
each grid uses `research_art_credit` in both languages in `_data/ui.yml`.
Review the disclosure if the number or origin of the illustrations changes.

The detail dialog uses the paper's `image`, `image_alt`, `visual_caption` and
`visual_points`. Keep these together with their Korean translations when
changing the research example.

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
lab's name, which is fine for a stub and wrong for anything else. The `ko/`
twin carries its own Korean `description` and `title`.

## Page lead lines (`_data/lab.yml`)

Each page's `lead` is one line about the content itself — never about the state
of the website. Lines like "migrated from the original Google homepage" or
"profiles can be added as the roster is finalized" describe the build rather
than the lab, and go stale silently. Every `lead` has a `lead_ko` beneath it.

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
