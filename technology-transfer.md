---
layout: default
title: Technology Transfer
description: "MS3L research outcomes moved into industrial practice through licensing and know-how consultancy."
---
{% assign transfer = site.data.lab.technology_transfer %}

<div class="page-wrap">
  <div class="container">
    <div class="page-card">
      <h1>Technology Transfer</h1>
      <p>{{ transfer.lead }}</p>
    </div>

    <div class="card-grid two impact-grid">
      {% for item in transfer.items %}
      <article class="card impact-experience-card">
        <h3>{{ item.title }}</h3>
        <p>{{ item.summary }}</p>
        {% if item.detail %}<p class="impact-experience-detail">{{ item.detail }}</p>{% endif %}
      </article>
      {% endfor %}
    </div>
  </div>
</div>
