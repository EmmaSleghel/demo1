import streamlit as st
import google.generativeai as genai
import json

st.set_page_config(page_title="AI Job Matcher", page_icon="🎯")

with st.sidebar:
    st.title("Configurare")
    api_key = st.text_input("Introdu Gemini API Key:", type="password")
    if api_key:
        genai.configure(api_key=api_key)

st.title("🎯 AI Job Match Analyzer")

col1, col2 = st.columns(2)
with col1:
    job_title = st.text_input("Job Title", value="Analyst")
    company = st.text_input("Companie", value="Google")
with col2:
    user_skills = st.text_area("Skill-urile tale", value="python, sql, excel")

job_description = st.text_area("Descrierea Jobului (opțional)")

if st.button("Analizează Potrivirea"):
    if not api_key:
        st.error("Introdu API Key în sidebar!")
    else:
        try:
            # --- LOGICĂ DINAMICĂ DE SELECȚIE MODEL ---
            available_models = [m.name for m in genai.list_models() if 'generateContent' in m.supported_generation_methods]
            
            # Încercăm să găsim cel mai bun model disponibil
            target_model = None
            for model_name in ['models/gemini-1.5-flash', 'models/gemini-1.5-pro', 'models/gemini-pro']:
                if model_name in available_models:
                    target_model = model_name
                    break
            
            if not target_model:
                target_model = available_models[0] # Fallback pe primul disponibil

            model = genai.GenerativeModel(target_model)
            
            prompt = f"""
            Analizează potrivirea pentru {job_title} la {company}.
            Skill-uri: {user_skills}.
            Returnează strict JSON:
            {{
                "match_score": 85,
                "top_skills_required": ["Python", "Analiză Date"],
                "missing_skills": ["Tableau"],
                "brief_analysis": "O analiză scurtă."
            }}
            """
            
            response = model.generate_content(prompt)
            # Curățare text pentru JSON
            res_text = response.text.strip().replace('```json', '').replace('```', '')
            data = json.loads(res_text)

            # --- AFIȘARE ---
            st.metric("Scor de Match", f"{data['match_score']}%")
            st.progress(data['match_score'] / 100)
            
            c1, c2 = st.columns(2)
            c1.success("### Skill-uri Cerute\n" + "\n".join([f"- {s}" for s in data['top_skills_required']]))
            c2.warning("### Gap-uri\n" + "\n".join([f"- {s}" for s in data['missing_skills']]))

        except Exception as e:
            st.error(f"Eroare detectată: {e}")
            st.info("Sfat: Verifică dacă API Key-ul este valid și dacă ai făcut 'pip install -U google-generativeai'.")
