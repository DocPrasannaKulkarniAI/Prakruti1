import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

@st.cache_data
def load_data():
    df = pd.read_csv("prakruti_score.csv", encoding="latin1")
    df.columns = df.columns.str.strip()
    df = df.rename(columns={
        'Sl.\nNo.': 'SlNo',
        'Dosha dominance': 'Dosha',
        'Question/statement': 'Question',
        'Guna': 'Guna',
        'Is your answer  the following?': 'Expected_Answer',
        'Scores to be allotted if your answer is the one that is mentioned in the previous column': 'Score'
    })
    # clean up blanks
    df['Question'] = df['Question'].fillna("Question missing – please verify source.")
    df['Expected_Answer'] = df['Expected_Answer'].fillna("Yes")
    df['Dosha'] = df['Dosha'].fillna("Kapha")
    df['Score'] = df['Score'].fillna(0)
    return df

df = load_data()

if "scores" not in st.session_state:
    st.session_state.scores = {"Vata": 0, "Pitta": 0, "Kapha": 0}
if "current_q" not in st.session_state:
    st.session_state.current_q = 0

st.title("🧬 Prakriti Self-Assessment App")
st.caption("Developed by Dr Prasanna Kulkarni – Atharva AyurTech")
st.write("Answer each question with **Yes** or **No** to identify your dominant Dosha (Vata, Pitta, Kapha).")

total_q = len(df)
current_q = st.session_state.current_q
progress = current_q / total_q
st.progress(progress, text=f"Progress – {int(progress*100)} % completed")

if current_q < total_q:
    row = df.iloc[current_q]
    st.subheader(f"Q{current_q + 1}: {row['Question']}")
    answer = st.radio("Choose your answer:", ["Yes", "No"], key=f"q{current_q}")
    if st.button("Next ➡️"):
        if answer == row["Expected_Answer"]:
            st.session_state.scores[row["Dosha"]] += row["Score"]
        st.session_state.current_q += 1
        st.rerun()
else:
    max_scores = {"Vata": 960, "Pitta": 600, "Kapha": 1440}
    percentages = {d: round((st.session_state.scores[d] / max_scores[d]) * 100, 2)
                   for d in st.session_state.scores}

    st.subheader("✅ Assessment Complete!")
    st.write("### Your Dosha Distribution (%)")
    st.write(percentages)
    dominant = max(percentages, key=percentages.get)
    st.success(f"🌿 Your dominant Prakriti is **{dominant}**")

    fig, ax = plt.subplots()
    ax.pie(percentages.values(), labels=percentages.keys(),
           autopct="%1.1f%%", startangle=90)
    ax.axis("equal")
    st.pyplot(fig)

    explanations = {
        "Vata": "💨 **Vata Prakriti** – creative, active, variable energy; needs warmth, regular meals, rest.",
        "Pitta": "🔥 **Pitta Prakriti** – intense, sharp intellect, strong digestion; benefits from cooling foods, calmness.",
        "Kapha": "💧 **Kapha Prakriti** – steady, compassionate, good stamina; needs stimulation, light diet, activity."
    }

    st.markdown("---")
    st.subheader("🩵 Interpretation")
    st.write(explanations[dominant])

    if st.button("🔁 Restart Assessment"):
        st.session_state.scores = {"Vata": 0, "Pitta": 0, "Kapha": 0}
        st.session_state.current_q = 0
        st.rerun()
