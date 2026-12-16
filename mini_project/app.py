import os
import json
from datetime import date, datetime

import pandas as pd
import streamlit as st
from groq import Groq

st.set_page_config(page_title="Internship Opportunity Matcher", page_icon="🎓", layout="wide")

REQUIRED_COLUMNS = [
    "internship_id", "company", "role", "skills_required",
    "mode", "city", "stipend", "deadline"
]
MODEL_NAME = "openai/gpt-oss-20b"

st.markdown("""
<style>
.main {background: #f6f8fc;}
.block-container {padding-top: 2rem; max-width: 1200px;}
.hero {padding: 1.5rem 1.8rem; border-radius: 18px; color: white;
       background: linear-gradient(115deg,#173b70,#2766a8); margin-bottom: 1.2rem;}
.hero h1 {color:white; margin-bottom:.25rem;}
.small-muted {color:#64748b; font-size:.9rem;}
.result-card {background:white; padding:1.1rem 1.25rem; border-radius:14px;
              border:1px solid #e5eaf2; margin:.65rem 0;}
.score {font-size:1.45rem; font-weight:800; color:#176b54;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🎓 Internship Opportunity Matcher</h1>
  <div>Find internships that match your skills, interests and preferences.</div>
</div>
""", unsafe_allow_html=True)

def load_dataset(uploaded_file=None):
    source = uploaded_file
    if source is None:
        source = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "internships.csv")
    return pd.read_csv(source)

def validate_dataset(data):
    if data.empty:
        return False, "The dataset is empty. Upload a valid CSV file."
    missing = [c for c in REQUIRED_COLUMNS if c not in data.columns]
    if missing:
        return False, "Missing required fields: " + ", ".join(missing)
    if data[REQUIRED_COLUMNS].isna().any().any():
        # Empty text values are not silently treated as valid records.
        data = data.dropna(subset=REQUIRED_COLUMNS)
    return True, ""

def get_api_key():
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        key = ""
    return key or os.getenv("GROQ_API_KEY", "")

def groq_json_call(client, system_prompt, user_prompt):
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    content = response.choices[0].message.content
    return json.loads(content)

def safe_date(value):
    return pd.to_datetime(value, errors="coerce").date()

def deadline_label(value):
    d = safe_date(value)
    if pd.isna(d):
        return "Deadline unavailable"
    days = (d - date.today()).days
    if days == 0:
        return "Deadline today"
    if days == 1:
        return "1 day left"
    return f"{days} days left"

def main():
    with st.sidebar:
        st.header("⚙️ Dataset")
        uploaded = st.file_uploader("Upload internship CSV", type=["csv"])
        st.caption("The app loads data/internships.csv automatically when no file is uploaded.")
        st.divider()
        st.caption(f"Groq model: `{MODEL_NAME}`")

    try:
        data = load_dataset(uploaded)
    except Exception as exc:
        st.error(f"Could not read the CSV file: {exc}")
        st.stop()

    ok, error = validate_dataset(data)
    if not ok:
        st.error(error)
        st.stop()

    data = data.copy()
    data["stipend"] = pd.to_numeric(data["stipend"], errors="coerce")
    data["deadline_parsed"] = pd.to_datetime(data["deadline"], errors="coerce").dt.date
    data["skills_required"] = data["skills_required"].fillna("").astype(str)
    data = data.dropna(subset=["deadline_parsed", "stipend"])
    data = data.drop_duplicates(subset=["internship_id"])

    # Critical assignment rule: expired opportunities are removed in Pandas BEFORE any AI call.
    active = data[data["deadline_parsed"] >= date.today()].copy()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total records", len(data))
    c2.metric("Active internships", len(active))
    c3.metric("Companies", active["company"].nunique())
    c4.metric("Remote roles", int((active["mode"].str.lower() == "remote").sum()))

    with st.expander("Preview dataset", expanded=False):
        st.dataframe(active[REQUIRED_COLUMNS], use_container_width=True)

    st.subheader("1. Tell us about yourself")
    profile_text = st.text_area(
        "Describe your skills, interests and preferences in plain English",
        placeholder="Example: I know Java, SQL and OOP. I am interested in backend developer internships in Chennai. Remote or hybrid is preferred. I expect at least ₹8,000 per month.",
        height=110,
    )

    col_a, col_b = st.columns(2)
    with col_a:
        mode_filter = st.multiselect("Preferred work mode", ["Remote", "Onsite", "Hybrid"])
        city_options = sorted(active["city"].dropna().astype(str).unique().tolist())
        city_filter = st.multiselect("Preferred cities", city_options)
    with col_b:
        role_options = sorted(active["role"].dropna().astype(str).unique().tolist())
        role_filter = st.multiselect("Preferred roles", role_options)
        min_stipend = st.number_input("Minimum monthly stipend (INR)", min_value=0, value=0, step=1000)

    if st.button("✨ Find my top 5 internships", type="primary", use_container_width=True):
        if not profile_text.strip():
            st.warning("Please describe your skills and preferences first.")
            st.stop()

        api_key = get_api_key()
        if not api_key:
            st.error("Groq API key not found. Add GROQ_API_KEY to .streamlit/secrets.toml or your environment.")
            st.stop()

        client = Groq(api_key=api_key)

        # Step 1 AI: extract a small structured student profile from free text.
        extract_system = (
            "Extract a student's internship preferences from text. "
            "Return only a JSON object with keys: skills (array of strings), "
            "interests (array of strings), preferred_roles (array of strings), "
            "preferred_cities (array of strings), preferred_modes (array of strings), "
            "minimum_stipend (number or null). Do not invent information. "
            "Use empty arrays and null when information is missing."
        )
        try:
            profile = groq_json_call(client, extract_system, profile_text)
            st.session_state["extracted_profile"] = profile
        except Exception as exc:
            st.error(f"Could not extract the profile from Groq: {exc}")
            st.stop()

        st.markdown("#### 2. Review extracted profile")
        st.json(profile)

        skills = profile.get("skills", [])
        if not isinstance(skills, list):
            skills = []
        skills_text = " ".join(str(x) for x in skills).lower()

        # Apply explicit UI selections and extracted profile preferences in Pandas BEFORE AI.
        filtered = active.copy()
        if mode_filter:
            filtered = filtered[filtered["mode"].isin(mode_filter)]
        elif profile.get("preferred_modes"):
            vals = [str(x).lower() for x in profile["preferred_modes"]]
            filtered = filtered[filtered["mode"].str.lower().isin(vals)]

        if city_filter:
            filtered = filtered[filtered["city"].isin(city_filter)]
        elif profile.get("preferred_cities"):
            vals = [str(x).lower() for x in profile["preferred_cities"]]
            filtered = filtered[filtered["city"].str.lower().isin(vals)]

        if role_filter:
            filtered = filtered[filtered["role"].isin(role_filter)]
        elif profile.get("preferred_roles"):
            vals = [str(x).lower() for x in profile["preferred_roles"]]
            role_mask = filtered["role"].str.lower().apply(
                lambda role: any(v in role for v in vals)
            )
            if role_mask.any():
                filtered = filtered[role_mask]

        requested_min = max(
            int(min_stipend),
            int(profile.get("minimum_stipend") or 0)
        )
        filtered = filtered[filtered["stipend"] >= requested_min]
        filtered = filtered[filtered["deadline_parsed"] >= date.today()]

        if filtered.empty:
            st.warning("No active internships match these filters. Try widening your city, role, mode or stipend preferences.")
            st.stop()

        # Send only relevant, filtered rows and necessary columns to the second AI call.
        prompt_columns = REQUIRED_COLUMNS
        candidate_rows = filtered[prompt_columns].head(60).to_dict(orient="records")
        recommend_system = (
            "You are an internship matching assistant. Recommend at most 5 records "
            "ONLY from the supplied candidates. Never invent or modify internship_id. "
            "Match based on skills and stated interests/preferences. Do not use gender, "
            "college name, or place of origin. A cover note must not claim skills absent "
            "from the student's profile. Return a JSON object with key 'recommendations' "
            "containing objects with keys: internship_id, match_score (integer 0-100), "
            "reason (short explanation), missing_skills (array of strings). "
            "Also return key 'cover_note' with a short honest cover note for the top match. "
            "If no candidate is meaningfully relevant, return an empty recommendations array "
            "and an empty cover_note."
        )
        recommend_user = json.dumps({
            "student_profile": profile,
            "candidates": candidate_rows
        }, ensure_ascii=False)

        with st.spinner("Finding and explaining your best matches..."):
            try:
                result = groq_json_call(client, recommend_system, recommend_user)
            except Exception as exc:
                st.error(f"Groq recommendation request failed: {exc}")
                st.stop()

        recommendations = result.get("recommendations", []) if isinstance(result, dict) else None
        if not isinstance(recommendations, list):
            st.error("The AI returned an invalid recommendations format.")
            st.stop()

        # Verify every AI-returned ID exists in the Pandas-filtered dataset.
        allowed = set(filtered["internship_id"].astype(str))
        verified = []
        seen = set()
        for item in recommendations:
            if not isinstance(item, dict):
                continue
            iid = str(item.get("internship_id", ""))
            if iid in allowed and iid not in seen:
                try:
                    item["match_score"] = max(0, min(100, int(item.get("match_score"))))
                except (TypeError, ValueError, OverflowError):
                    st.error("The AI returned an invalid match score. Please try again.")
                    st.stop()
                verified.append(item)
                seen.add(iid)
        if not verified:
            st.warning("No valid recommendations were returned for this profile.")
            st.stop()

        verified.sort(key=lambda x: int(x.get("match_score", 0)), reverse=True)
        lookup = filtered.set_index(filtered["internship_id"].astype(str), drop=False)

        st.subheader("3. Your top internship matches")
        for rank, item in enumerate(verified[:5], start=1):
            row = lookup.loc[str(item["internship_id"])]
            score = max(0, min(100, int(item.get("match_score", 0))))
            st.markdown(f"""
            <div class="result-card">
              <div style="display:flex;justify-content:space-between;gap:1rem;align-items:center;">
                <div><b>#{rank} · {row['company']}</b><br><span>{row['role']}</span></div>
                <div class="score">{score}% match</div>
              </div>
            </div>
            """, unsafe_allow_html=True)
            st.write(f"**Why it matches:** {item.get('reason', 'No explanation provided.')}")
            missing = item.get("missing_skills", [])
            st.write("**Skills to strengthen:** " + (", ".join(map(str, missing)) if missing else "No specific gaps identified."))
            st.caption(
                f"ID: {row['internship_id']} · {row['city']} · {row['mode']} · "
                f"₹{int(row['stipend']):,}/month · Deadline: {row['deadline']} ({deadline_label(row['deadline'])})"
            )
            st.divider()

        st.subheader("4. Cover note for your top match")
        cover_note = result.get("cover_note", "")
        st.text_area("Review and edit before sending", value=str(cover_note), height=150)
        if cover_note:
            st.code(str(cover_note), language=None)
            st.caption("The cover note is AI-generated. Review it for accuracy before using it.")

    st.divider()
    st.caption(
        "Responsible AI: Recommendations are based on stated skills and preferences. "
        "The system does not rank using gender, college name or place of origin. "
        "Do not upload real personal or confidential information."
    )

if __name__ == "__main__":
    main()
