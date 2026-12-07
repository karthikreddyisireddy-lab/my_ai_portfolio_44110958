# Prompts used by Internship Opportunity Matcher

## Prompt 1 — Student profile extraction
Extract a student's internship preferences from free text. Return only JSON with keys:
skills (array), interests (array), preferred_roles (array), preferred_cities (array),
preferred_modes (array), minimum_stipend (number or null). Do not invent information.
Use empty arrays and null when information is missing.

## Prompt 2 — Internship recommendations
Recommend at most 5 internships only from the supplied filtered candidates. Never invent
or modify internship_id. Return JSON with recommendations containing internship_id,
match_score, reason, missing_skills, and cover_note for the top match. Do not use gender,
college name, or place of origin. Do not claim skills the student did not list.
