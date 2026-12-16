# 5 Prompt Templates

Run both versions of each prompt, then score each output from 1 to 5.

## 1. Profile extraction
**Before:** Get the skills from this student text: {text}

**After:** Extract internship preferences from the text below. Return only JSON with keys skills, interests, preferred_roles, preferred_cities, preferred_modes (arrays) and minimum_stipend (number or null). Do not invent information. Text: {text}

**Score:** before __/5, after __/5

## 2. Internship ranking
**Before:** Suggest internships for this student: {profile} {internships}

**After:** Recommend at most 5 internships only from the candidates below. Never invent or change internship_id. For each give match_score (0-100), a short reason and missing_skills. Ignore gender, college and place of origin. Profile: {profile} Candidates: {internships}

**Score:** before __/5, after __/5

## 3. Customer support reply
**Before:** A customer is angry because order #4582 is delayed by 5 days and wants a refund. Write a calm, polite 4-line reply.

**After:** You are a support agent. Order #{order_id} is {days} days late and the customer wants a refund. Policy: {policy}. Write a calm, polite reply of 4 lines. Apologise once, state the next step, and promise nothing outside the policy.

**Score:** before __/5, after __/5

## 4. Research paper search
**Before:** Give me 6 research papers about Stack Overflow issues.

**After:** I am a third-year CSE student studying Stack Overflow issues. List up to 6 open-access papers with title, authors, year and link. Include only papers you are sure exist, say what you are unsure of, and return fewer than 6 if needed.

**Score:** before __/5, after __/5

## 5. Text to JSON
**Before:** Convert these internship details to JSON: {text}

**After:** Extract internships from the text below. Return only raw JSON: an array of objects with internship_id, company, role, skills_required, mode, city, stipend, deadline (YYYY-MM-DD). Use null for anything missing. No extra text or code fences. Text: {text}

**Score:** before __/5, after __/5
