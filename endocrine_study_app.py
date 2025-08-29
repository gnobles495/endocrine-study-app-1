
import streamlit as st
import random, json, io
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Unit V: Endocrine Self‑Study", page_icon="🧠", layout="centered")

DEFAULT_QBANK_JSON = json.dumps([
    {"unit":"Endocrine","topic":"Foundations","stem":"What are endocrine glands?","choices":["Organs that secrete hormones into the bloodstream","Ducts that carry enzymes to the small intestine","Neurons that transmit electrical impulses","Lymph nodes that filter plasma proteins"],"answer_index":0,"rationale":"Endocrine glands release hormones directly into blood; exocrine glands use ducts.","tags":["definition"]},
    {"unit":"Endocrine","topic":"Pancreas","stem":"Insulin’s main effect on blood glucose is to _____.","choices":["decrease glucose by facilitating cellular uptake","increase glucose by stimulating glycogenolysis","have no effect on glucose","increase glucose by promoting gluconeogenesis"],"answer_index":0,"rationale":"Insulin promotes uptake of glucose into cells and glycogen synthesis.","tags":["hormone_action"]},
    {"unit":"Endocrine Disorders","topic":"Thyroid","stem":"Graves disease typically causes:","choices":["Autoimmune hyperthyroidism","Hypothyroidism due to iodine deficiency","Euthyroid goiter without hormone change","Thyroid cancer"],"answer_index":0,"rationale":"TSH‑receptor antibodies stimulate the thyroid (↑T3/T4).","tags":["autoimmune"]}
])

def load_default_bank():
    return json.loads(DEFAULT_QBANK_JSON)

def bank_to_df(bank):
    rows = []
    for i, q in enumerate(bank, 1):
        rows.append({
            "id": i,
            "unit": q.get("unit", "Endocrine"),
            "topic": q.get("topic", ""),
            "stem": q["stem"],
            "choices": " | ".join(q["choices"]),
            "answer_index": q["answer_index"],
            "rationale": q.get("rationale", ""),
            "tag": ",".join(q.get("tags", [])),
        })
    return pd.DataFrame(rows)

def df_to_bank(df):
    bank = []
    for _, row in df.iterrows():
        choices = [c.strip() for c in str(row["choices"]).split("|")]
        bank.append({
            "unit": str(row.get("unit", "Endocrine")),
            "topic": str(row.get("topic", "")),
            "stem": str(row["stem"]).strip(),
            "choices": choices,
            "answer_index": int(row["answer_index"]),
            "rationale": str(row.get("rationale", "")),
            "tags": [t.strip() for t in str(row.get("tag", "")).split(",") if t.strip()],
        })
    return bank

def export_results_csv(results):
    df = pd.DataFrame(results)
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download Results (CSV)", data=csv, file_name="endocrine_results.csv", mime="text/csv")

def shuffle_choices(question):
    idxs = list(range(len(question["choices"])))
    random.shuffle(idxs)
    choices = [question["choices"][i] for i in idxs]
    new_answer_index = idxs.index(question["answer_index"])
    return choices, new_answer_index

st.sidebar.title("Unit V: Endocrine 🧪")
st.sidebar.caption("Self‑study app: Learn • Quiz • Adaptive Review • Export")
mode = st.sidebar.radio("Mode", ["Learn (Flashcards)", "Quiz (MCQ)", "Adaptive Review"], index=1)
num_q = st.sidebar.slider("Number of questions (Quiz/Adaptive)", min_value=5, max_value=40, value=10, step=1)

with st.expander("📥 Optional: Load/Extend Question Bank (CSV)"):
    st.write("Upload a CSV with columns: **stem, choices (pipe‑separated), answer_index, rationale, topic, tag**")
    uploaded = st.file_uploader("Upload CSV to replace/extend bank", type=["csv"], accept_multiple_files=False)
    extend = st.checkbox("Extend default bank instead of replacing", value=False)
    default_bank = load_default_bank()

    if uploaded:
        df = pd.read_csv(uploaded)
        user_bank = df_to_bank(df)
        bank = (default_bank + user_bank) if extend else user_bank
        st.success(f"Loaded {len(bank)} questions")
    else:
        bank = default_bank

    st.download_button(
        "Download Current Bank (CSV)",
        data=bank_to_df(bank).to_csv(index=False).encode("utf-8"),
        file_name="endocrine_bank.csv",
        mime="text/csv"
    )

if mode == "Learn (Flashcards)":
    st.header("Learn: Flashcards")
    topics = sorted(set(q.get("topic","") for q in bank if q.get("topic","")))
    chosen_topic = st.selectbox("Filter by topic (optional)", ["All"] + topics)
    filt = [q for q in bank if chosen_topic == "All" or q.get("topic","") == chosen_topic]
    if not filt:
        st.info("No items match this filter.")
        st.stop()

    idx = st.number_input("Card #", min_value=1, max_value=len(filt), value=1)
    q = filt[idx-1]
    with st.container(border=True):
        st.subheader("Prompt")
        st.write(q["stem"])
        if st.toggle("Show answer/choices"):
            st.markdown("**Choices**")
            for i, c in enumerate(q["choices"]):
                st.write(f"- {chr(65+i)}. {c}")
            st.markdown(f"**Correct:** {chr(65+q['answer_index'])}")
            if q.get("rationale"):
                st.info(q["rationale"])

if mode == "Quiz (MCQ)":
    st.header("Quiz (MCQ)")
    import random
    questions = random.sample(bank, k=min(num_q, len(bank)))
    if "quiz_state" not in st.session_state:
        st.session_state.quiz_state = {
            "qindex": 0, "score": 0, "results": [], "done": False,
            "questions": questions
        }
    qs = st.session_state.quiz_state

    if not qs["done"]:
        q = qs["questions"][qs["qindex"]]
        choices, answer_idx = shuffle_choices(q)

        st.subheader(f"Question {qs['qindex']+1} of {len(qs['questions'])}")
        st.write(q["stem"])

        picked = st.radio("Select one:", [f"{chr(65+i)}. {c}" for i, c in enumerate(choices)], index=None)
        if st.button("Submit"):
            if picked is None:
                st.warning("Please pick an option.")
            else:
                chosen_idx = [i for i,_ in enumerate(choices) if picked.startswith(chr(65+i))][0]
                correct = (chosen_idx == answer_idx)
                qs["score"] += 1 if correct else 0
                qs["results"].append({
                    "stem": q["stem"],
                    "chosen": choices[chosen_idx],
                    "correct_choice": choices[answer_idx],
                    "correct": correct,
                    "topic": q.get("topic",""),
                    "rationale": q.get("rationale","")
                })
                if correct:
                    st.success("✅ Correct")
                else:
                    st.error(f"❌ Incorrect. Correct answer: {choices[answer_idx]}")
                if q.get("rationale"):
                    st.info(q["rationale"])

                if qs["qindex"] + 1 < len(qs["questions"]):
                    if st.button("Next"):
                        qs["qindex"] += 1
                        st.rerun()
                else:
                    qs["done"] = True
                    st.rerun()

    if qs["done"]:
        st.subheader("Results")
        st.write(f"Score: **{qs['score']} / {len(qs['questions'])}**")
        import pandas as pd
        df = pd.DataFrame(qs["results"])
        st.dataframe(df)
        st.download_button("Download Results (CSV)", data=df.to_csv(index=False).encode("utf-8"), file_name="endocrine_results.csv", mime="text/csv")
        if st.button("Restart Quiz"):
            del st.session_state.quiz_state
            st.rerun()

if mode == "Adaptive Review":
    st.header("Adaptive Review")
    st.caption("Missed questions reappear with similar items until you master them (3 consecutive correct).")
    if "adaptive" not in st.session_state:
        st.session_state.adaptive = {
            "mastery": {i: 0 for i in range(len(bank))},
            "history": [],
            "last_idx": None,
        }
    A = st.session_state.adaptive
    pool = sorted(A["mastery"].items(), key=lambda kv: kv[1])
    pool = [i for i, m in pool if m < 3]
    if not pool:
        st.success("🎉 Mastery achieved across the bank (3/3 correct for each).")
        import pandas as pd
        df = pd.DataFrame(A["history"])
        st.dataframe(df)
        st.download_button("Download Results (CSV)", data=df.to_csv(index=False).encode("utf-8"), file_name="endocrine_results.csv", mime="text/csv")
        if st.button("Reset Mastery"):
            del st.session_state.adaptive
            st.rerun()
        st.stop()

    import random
    candidates = [i for i in pool if i != A["last_idx"]] or pool
    q_idx = random.choice(candidates)
    q = bank[q_idx]
    choices, answer_idx = shuffle_choices(q)
    st.subheader(f"Practice Item (mastery {A['mastery'][q_idx]}/3)")
    st.write(q["stem"])
    picked = st.radio("Select one:", [f"{chr(65+i)}. {c}" for i, c in enumerate(choices)], index=None, key=f"pick_{q_idx}_{A['mastery'][q_idx]}")
    if st.button("Check Answer"):
        if picked is None:
            st.warning("Please pick an option.")
        else:
            chosen_idx = [i for i,_ in enumerate(choices) if picked.startswith(chr(65+i))][0]
            correct = (chosen_idx == answer_idx)
            if correct:
                A["mastery"][q_idx] += 1
                st.success(f"✅ Correct ({A['mastery'][q_idx]}/3)")
            else:
                A["mastery"][q_idx] = max(0, A["mastery"][q_idx]-1)
                st.error(f"❌ Incorrect. Correct answer: {choices[answer_idx]}")
            if q.get("rationale"):
                st.info(q["rationale"])
            A["history"].append({
                "stem": q["stem"],
                "chosen": choices[chosen_idx],
                "correct_choice": choices[answer_idx],
                "correct": correct,
                "topic": q.get("topic",""),
                "mastery_after": A["mastery"][q_idx],
                "rationale": q.get("rationale","")
            })
            A["last_idx"] = q_idx
            st.rerun()

st.divider()
st.caption("Tip: Upload a CSV to extend the bank. Export your results for gradebook records.")
