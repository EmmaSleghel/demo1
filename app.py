import streamlit as st
import google.generativeai as genai
import json
import pandas as pd

# Configurare pagină
st.set_page_config(page_title="AI Job Matcher", page_icon="🎯", layout="centered")

# Stil personalizat pentru bare și design
st.markdown("""
    <style>
    .main { background-color: #f5f7f9; }
    .stProgress > div > div > div > div { background-image: linear-gradient(to right, #ff4b4b, #29f566); }
    </style>
    """, unsafe_allow_html=True)

# --- Sidebar pentru Configurare ---
with st.sidebar:
    st.title("Settings")
    api_key = st.text_input("Introdu Gemini API Key:", type="password")
    if api_key:
        genai.configure(api_key=api_key)
    st.info("Obține un key gratuit de la Google AI Studio.")

# --- Interfața Principală ---
st.title("🎯 AI Job Match Analyzer")
st.write("Verifică cât de bine te potrivești cu rolul dorit folosind AI.")

col1, col2 = st.columns(2)
with col1:
    job_title = st.text_input("Job Title", placeholder="ex: Data Scientist")
    company = st.text_input("Companie", placeholder="ex: Google")
with col2:
    user_skills = st.text_area("Skill-urile tale (separate prin virgulă)", placeholder="Python, SQL, Management...")

job_description = st.text_area("Descrierea Jobului (opțional, pentru precizie mai mare)", height=150)

if st.button("Analizează Potrivirea"):
    if not api_key:
        st.error("Te rog introdu cheia API în sidebar!")
    elif not job_title or not user_skills:
        st.warning("Te rog completează Job Title și Skill-urile tale.")
    else:
        try:
            model = genai.GenerativeModel('gemini-1.5-flash-latest')
            
            prompt = f"""
            Analizează potrivirea dintre un candidat și un job.
            Job: {job_title} la {company}
            Skill-uri utilizator: {user_skills}
            Descriere job: {job_description}

            Returnează DOAR un obiect JSON valid cu următoarea structură:
            {{
                "match_score": (număr între 0 și 100),
                "top_skills_required": ["skill1", "skill2", "skill3", "skill4", "skill5"],
                "missing_skills": ["gap1", "gap2", "gap3"],
                "brief_analysis": "o scurtă explicație de 2 propoziții"
            }}
            """
            
            with st.spinner('Gemini analizează datele...'):
                response = model.generate_content(prompt)
                # Curățare răspuns pentru a asigura formatul JSON
                clean_json = response.text.replace('```json', '').replace('```', '').strip()
                data = json.loads(clean_json)

            # --- Afișare Rezultate ---
            st.divider()
            
            # Scor circular/bară
            score = data['match_score']
            st.subheader(f"Scor de Match: {score}%")
            st.progress(score / 100)
            
            if score >= 70:
                st.success("Potrivire excelentă!")
            elif score >= 40:
                st.warning("Potrivire medie. Mai ai puțin de lucrat la skill-uri.")
            else:
                st.error("Potrivire scăzută pentru acest rol.")

            # Top Skills și Gaps
            c1, c2 = st.columns(2)
            
            with c1:
                st.write("### ✅ Top 5 Skill-uri Cerute")
                for s in data['top_skills_required']:
                    st.write(f"- {s}")
            
            with c2:
                st.write("### 🚩 Gap-uri identificate")
                for g in data['missing_skills']:
                    st.write(f" :red[{g}]")

            st.info(f"**Analiza AI:** {data['brief_analysis']}")

        except Exception as e:
            st.error(f"A apărut o eroare: {e}")

# Footer
st.markdown("---")
st.caption("Creat cu Streamlit & Google Gemini API")
