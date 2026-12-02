---
layout: default
title: Principal Investigator
description: "Jihoon Kim, Principal Researcher at KRICT and Associate Professor at UST, leads MS3L. Career, biography and research interests."
---
{% assign pi = site.data.lab.introduction.principal_investigator %}
{% assign member_pi = site.data.members | where: "role_group", "Principal Investigator" | first %}

<div class="page-wrap">
  <div class="container">
    <div class="profile-card pi-profile-card">
      <div class="profile-photo pi-profile-photo">
        {% if member_pi.image_url %}
        <img src="{{ member_pi.image_url | relative_url }}" alt="{{ member_pi.name }} profile photo" loading="lazy">
        {% endif %}
      </div>
      <div class="profile-body">
        <div class="profile-label">Principal Investigator</div>
        <h2>{{ member_pi.name }}</h2>

        <div class="pi-current">
          <div class="pi-current-head">
            <span class="pi-current-label">Current positions</span>
            <span class="pi-current-period">{{ pi.current_period }}</span>
          </div>
          <ul class="pi-positions">
            {% for position in pi.current_positions %}
            <li>
              <span class="pi-position-title">{{ position.title }}</span>
              <span class="pi-position-org">{{ position.organization }}</span>
            </li>
            {% endfor %}
          </ul>
        </div>

        <p class="pi-research-focus"><strong>Research focus:</strong> {{ member_pi.research }}</p>
        {% include profile-links.html person=member_pi class="pi-links" %}

        <h3 class="pi-career-heading">Career history</h3>
        <ul class="pi-career">
          {% for item in pi.career %}
          <li class="pi-career-item">
            <span class="pi-career-period">{{ item.period }}</span>
            <span class="pi-career-role">
              <span class="pi-career-title">{{ item.title }}</span>
              <span class="pi-career-affiliation">{{ item.affiliation }}{% if item.note %} ({{ item.note }}){% endif %}</span>
            </span>
          </li>
          {% endfor %}
        </ul>
      </div>
    </div>

    <div class="pi-details">
      {% if pi.biography %}
      <section class="page-card pi-detail-card">
        <h2>Short Biography</h2>
        {% for paragraph in pi.biography %}
        <p>{{ paragraph }}</p>
        {% endfor %}
      </section>
      {% endif %}

      {% if pi.research_interests %}
      <section class="page-card pi-detail-card">
        <h2>Research Interests</h2>
        {% for paragraph in pi.research_interests %}
        <p>{{ paragraph }}</p>
        {% endfor %}
      </section>
      {% endif %}
    </div>
  </div>
</div>
