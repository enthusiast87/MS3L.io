---
layout: default
title: Publications
description: "Peer-reviewed publications from MS3L and its principal investigator, from Science and Nature Sustainability to Journal of Membrane Science, with featured papers and their key figures."
---
{% assign lab = site.data.lab %}
{%- comment -%}
  Braces for the BibTeX blocks further down. Liquid reads two opening braces
  as the start of an output tag, so a brace that touches one has to come out
  of a variable.
{%- endcomment -%}
{% assign ob = "{" %}
{% assign cb = "}" %}

<div class="page-wrap">
  <div class="container publications-page">
    <div class="page-card">
      <h1>{{ lab.publications.title }}</h1>
      <p>{{ lab.publications.lead }}</p>
    </div>

    {% assign featured = site.data.publications | where: "featured", true %}
    {% if featured.size > 0 %}
    <details class="publication-featured-section">
      <summary class="featured-toggle">
        <h2 class="section-title section-title-sm">Featured <span class="featured-count">{{ featured.size }}</span><svg class="featured-chevron" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></h2>
      </summary>
      {%- comment -%}
        One paper at a time, key figure beside the summary. Every slide is in the
        markup; the layout script hides all but one and wires the arrows and
        dots, so with scripting off the slides simply stack.
      {%- endcomment -%}
      <div class="featured-carousel" data-carousel tabindex="-1">
        <div class="featured-stage">
          {% for item in featured %}
          <article class="featured-slide" data-slide>
            {% if item.image %}
            <figure class="featured-figure">
              <img src="{{ item.image | relative_url }}" alt="{{ item.image_alt | default: item.title }}" loading="lazy">
            </figure>
            {% endif %}
            <div class="featured-body">
              <div class="publication-badge">{{ item.venue }} &middot; {{ item.year }}</div>
              {% if item.url %}
              <h3><a class="publication-link" href="{{ item.url }}">{{ item.title }}</a></h3>
              {% else %}
              <h3>{{ item.title }}</h3>
              {% endif %}
              {% if item.summary %}<p class="featured-summary">{{ item.summary }}</p>{% endif %}
              {% if item.authors %}<p class="publication-authors">{% include highlight-members.html text=item.authors %}</p>{% endif %}
              {% if item.url %}<a class="featured-cta" href="{{ item.url }}">Read the paper &rarr;</a>{% endif %}
            </div>
          </article>
          {% endfor %}
        </div>
        <div class="featured-nav">
          <button class="featured-arrow" type="button" data-carousel-prev aria-label="Previous paper">&lsaquo;</button>
          <div class="featured-thumbs" data-carousel-thumbs>
            {% for item in featured %}
            <button class="featured-thumb" type="button" data-carousel-go="{{ forloop.index0 }}" aria-label="{{ item.title | escape }}">
              {% if item.thumbnail or item.image %}<img src="{{ item.thumbnail | default: item.image | relative_url }}" alt="" loading="lazy">{% endif %}
              <span class="featured-thumb-label">{{ item.venue }} &middot; {{ item.year }}</span>
            </button>
            {% endfor %}
          </div>
          <span class="featured-counter" data-carousel-counter></span>
          <button class="featured-arrow" type="button" data-carousel-next aria-label="Next paper">&rsaquo;</button>
        </div>
      </div>
    </details>
    {% endif %}

    <div class="pub-list-head">
      <h2 class="section-title section-title-sm all-publications-title">All publications</h2>
      {%- comment -%}
        Text and year filter. The layout script shows it and does the
        filtering; without scripting the list below is simply the whole list.
      {%- endcomment -%}
      <form class="pub-filter" data-pub-filter role="search" onsubmit="return false">
        <input type="search" data-pub-search aria-label="Filter publications by title, author or journal" placeholder="Title, author or journal" autocomplete="off">
        <select data-pub-year aria-label="Year">
          <option value="">All years</option>
          {% assign years = site.data.publications | map: "year" | uniq %}
          {% for y in years %}<option value="{{ y }}">{{ y }}</option>{% endfor %}
        </select>
        <span class="pub-filter-count" data-pub-count aria-live="polite"></span>
      </form>
    </div>
    <div class="pub-list">
      {% assign prev_year = "" %}
      {% for item in site.data.publications %}
      <article class="pub-row{% if item.year != prev_year %} pub-year-start{% endif %}" data-year="{{ item.year }}">
        <div class="pub-year">{{ item.year }}</div>
        <div>
          {% if item.url %}
          <h3 class="pub-title"><a class="publication-link" href="{{ item.url }}">{{ item.title }}</a></h3>
          {% else %}
          <h3 class="pub-title">{{ item.title }}</h3>
          {% endif %}
          <p class="pub-meta">{{ item.venue }}{% if item.volume or item.pages %}<span class="pub-vol">{{ item.volume }}{% if item.volume and item.pages %}, {% endif %}{{ item.pages | replace: "-", "–" }}</span>{% endif %}</p>
          {% if item.authors %}
          <p class="pub-authors">{% include highlight-members.html text=item.authors %}</p>
          {% endif %}
          {% if item.support %}
          <p class="publication-support"><strong>Support:</strong> {{ item.support }}</p>
          {% endif %}
          {% if item.doi %}
          {%- comment -%}
            BibTeX from the entry's own fields. The key is first author's
            surname, year and the first word of the title (the second when the
            first is an article); authors are the comma-separated string with
            the * and † markers dropped. The venue's "&" becomes "\&", written
            as "\\&" here because Ruby's gsub reads "\&" in a replacement as the
            matched text (so the local python-liquid replica shows "\\&").
          {%- endcomment -%}
          {%- assign bib_surname = item.authors | split: ", " | first | remove: "*" | remove: "†" | split: " " | last | downcase -%}
          {%- assign bib_words = item.title | split: " " -%}
          {%- assign bib_word = bib_words[0] | downcase -%}
          {%- if bib_word == "a" or bib_word == "an" or bib_word == "the" -%}{%- assign bib_word = bib_words[1] | downcase -%}{%- endif -%}
          {%- assign bib_word = bib_word | remove: ":" | remove: "," | remove: "(" | remove: ")" -%}
          {%- assign bib_authors = item.authors | remove: "*" | remove: "†" | split: ", " | join: " and " -%}
          <details class="pub-cite">
            <summary>Cite</summary>
            <div class="pub-cite-panel">
<pre class="pub-bibtex">@article{{ ob }}{{ bib_surname }}{{ item.year }}{{ bib_word }},
  title = {{ ob }}{{ ob }}{{ item.title | escape }}{{ cb }}{{ cb }},
  author = {{ ob }}{{ bib_authors | escape }}{{ cb }},
  journal = {{ ob }}{{ item.venue | replace: "&", "\\&" | escape }}{{ cb }},
  year = {{ ob }}{{ item.year }}{{ cb }},{% if item.volume %}
  volume = {{ ob }}{{ item.volume }}{{ cb }},{% endif %}{% if item.pages %}
  pages = {{ ob }}{{ item.pages | replace: "-", "--" }}{{ cb }},{% endif %}
  doi = {{ ob }}{{ item.doi }}{{ cb }}
{{ cb }}</pre>
              <button class="pub-copy" type="button" data-copy-bibtex>Copy</button>
            </div>
          </details>
          {% endif %}
        </div>
      </article>
      {% assign prev_year = item.year %}
      {% endfor %}
      <p class="pub-empty" data-pub-empty hidden>No publications match. Clear the filter to see the full list.</p>
    </div>
  </div>
</div>
