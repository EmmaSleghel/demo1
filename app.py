import streamlit as st
import google.generativeai as genai
import json
import re

# Configurare pagină
st.set_page_config(page_title="Job Match Analyzer", page_icon="💼", layout="wide")

# Sidebar pentru API Key
with st.sidebar:
    st.title("Setări")
    api_key = st.text_input("Introdu Gemini API Key:", type="password")
    st.info("Obține un key de la Google AI Studio")

# Interfața principală
st.title("🚀 Analiză Potrivire Job")
st.markdown("Verifică cât de bine te potrivești cu rolul dorit folosind AI.")

col1, col2 = st.columns(2)

with col1:
    job_title = st.text_input("Job Title", placeholder="ex: Data Scientist")
    company = st.text_input("Companie", placeholder="ex: Google")
    
with col2:
    user_skills = st.text_area("Skill-urile tale (separate prin virgulă)", 
                               placeholder="Python, SQL, Machine Learning, Communication...")

job_description = st.text_area("Descrierea Jobului (Copy-paste aici)", height=200)

if st.button("Analizează Potrivirea"):
    if not api_key:
        st.error("Te rog introdu cheia API în sidebar!")
    elif not job_description or not user_skills:
        st.warning("Te rog completează descrierea jobului și skill-urile tale.")
    else:
        try:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('models/gemini-1.5-flash')
            prompt = f"""
            Ești un expert în recrutare. Analizează potrivirea dintre acest candidat și jobul descris.
            
            Job: {job_title} la {company}
            Descriere Job: {job_description}
            Skill-uri Candidat: {user_skills}
            
            Returnează DOAR un obiect JSON cu următoarea structură:
            {{
                "score": (număr între 0 și 100),
                "top_skills": ["skill1", "skill2", "skill3", "skill4", "skill5"],
                "gaps": ["gap1", "gap2", "gap3"],
                "feedback": "scurt feedback de 2 propoziții"
            }}
            """

            with st.spinner('Gemini analizează datele...'):
                response = model.generate_content(prompt)
                
                # Curățare text pentru a extrage doar JSON-ul (în caz că Gemini pune markdown)
                json_match = re.search(r'\{.*\}', response.text, re.DOTALL)
                if json_match:
                    data = json.loads(json_match.group())
                    
                    st.divider()
                    
                    # Afișare Scor
                    score = data['score']
                    st.subheader(f"Scor de Match: {score}%")
                    
                    # Culoare bară în funcție de scor
                    color = "green" if score > 70 else "orange" if score > 40 else "red"
                    st.progress(score / 100)
                    
                    col_a, col_b = st.columns(2)
                    
                    with col_a:
                        st.markdown("### ✅ Top 5 Skill-uri Cerute")
                        for skill in data['top_skills']:
                            st.write(f"- {skill}")
                            
                    with col_b:
                        st.markdown("### 🚩 Gap-uri Identificate")
                        for gap in data['gaps']:
                            st.write(f"❌ {gap}")
                            
                    st.info(f"**Feedback AI:** {data['feedback']}")
                    
                else:
                    st.error("Eroare la procesarea răspunsului de la AI.")

        except Exception as e:
            st.error(f"A apărut o eroare: {e}")

# Footer
st.markdown("---")
st.caption("Creat cu Streamlit și Google Gemini API")
