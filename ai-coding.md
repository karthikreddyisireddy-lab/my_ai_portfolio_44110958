# AI Coding: Bug Found and Fixed

**Tool:** Claude
**File:** `mini_project/app.py`

**Bug:** The dataset preview showed expired internships, which breaks the project's critical rule.

**How it was found:** I asked Claude to check my repository against the AI-47 brief.

**Before**
```python
st.dataframe(data[REQUIRED_COLUMNS], use_container_width=True)
```

**After**
```python
st.dataframe(active[REQUIRED_COLUMNS], use_container_width=True)
```

**Result:** With the 120-row dataset on 16-12-2026, the preview shows 59 active rows.
