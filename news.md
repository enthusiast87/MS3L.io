---
layout: default
title: News
description: "Milestones from MS3L at KRICT, with awards, press coverage, graduations and new members."
---
{% assign lab = site.data.lab %}

<div class="page-wrap">
  <div class="container">
    <div class="page-card">
      <h1>{{ lab.news_page.title }}</h1>
      <p>{{ lab.news_page.lead }}</p>
    </div>

    <div class="news-feed">
      {% for item in site.data.news %}
      <article class="news-card{% unless item.image %} news-card-text-only{% endunless %}">
        {% if item.image %}
        <div class="news-card-media">
          <img src="{{ item.image | relative_url }}" alt="{{ item.image_alt | default: item.title }}"{% if item.image_width %} width="{{ item.image_width }}" height="{{ item.image_height }}"{% endif %} loading="lazy">
        </div>
        {% endif %}

        <div class="news-card-body">
          <div class="list-meta">{{ item.date | date: "%B %-d, %Y" }}</div>

          {% if item.url %}
          <h2 class="news-card-title"><a class="publication-link" href="{{ item.url }}">{{ item.title }}</a></h2>
          {% else %}
          <h2 class="news-card-title">{{ item.title }}</h2>
          {% endif %}

          {% if item.summary %}<p>{{ item.summary }}</p>{% endif %}
          {% if item.note %}<p class="news-note">{{ item.note }}</p>{% endif %}

          {% if item.links %}
          <div class="news-link-chips">
            <span class="news-links-label-chip">Related</span>
            {% for link in item.links %}
            <a class="news-link-chip" href="{{ link.url }}">{{ link.label }}</a>
            {% endfor %}
          </div>
          {% endif %}
        </div>
      </article>
      {% endfor %}
    </div>
  </div>
</div>
