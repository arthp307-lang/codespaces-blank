
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="LearnMate AI",
    page_icon="🎓",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #0f172a;
    color: white;
}
h1, h2, h3, p, label {
    color: white;
}
[data-testid="stChatMessage"] {
    background-color: #1e293b;
    border-radius: 14px;
    padding: 12px;
}
div.stButton > button {
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# SESSION DATA
if "messages" not in st.session_state:
    st.session_state.messages = []

if "questions" not in st.session_state:
    st.session_state.questions = 0

if "correct" not in st.session_state:
    st.session_state.correct = 0

if "topics" not in st.session_state:
    st.session_state.topics = set()

# SIDEBAR
with st.sidebar:
    st.title("🎓 LearnMate AI")
    st.caption("Learn more. Understand better.")

    api_key = st.text_input(
        "Gemini API Key",
        type="password"
    )

    st.divider()
    st.subheader("Learning Settings")

    subject = st.selectbox(
        "Subject",
        ["General", "Mathematics", "Science",
         "History", "Programming", "English"]
    )

    grade = st.selectbox(
        "Learning Level",
        ["Middle School", "High School",
         "College", "Beginner", "Advanced"]
    )

    mode = st.selectbox(
        "Learning Mode",
        ["Teach Me", "Give Me a Hint",
         "Practice Quiz", "Check My Understanding"]
    )

    st.divider()

    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.rerun()

# MAIN DASHBOARD
st.title("🎓 LearnMate AI")
st.caption("Your personal AI learning assistant.")

tab1, tab2 = st.tabs(["💬 AI Tutor", "📊 Learning Progress"])

with tab2:
    st.header("Your Learning Progress")
    st.write("Keep track of your learning journey!")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Questions Asked", st.session_state.questions)

    with col2:
        st.metric("Correct Answers", st.session_state.correct)

    with col3:
        score = (
            round(st.session_state.correct /
                  st.session_state.questions * 100)
            if st.session_state.questions > 0
            else 0
        )
        st.metric("Knowledge Score", f"{score}%")

    st.divider()

    st.subheader("Topics Explored")

    if st.session_state.topics:
        for topic in sorted(st.session_state.topics):
            st.success(f"📚 {topic}")
    else:
        st.info("Your explored topics will appear here.")

    st.divider()
    st.caption(
        "Progress is currently saved for this session only."
    )

with tab1:
    st.header("What would you like to learn?")

    if not st.session_state.messages:
        st.info(
            "Welcome! Ask a question, explore a new subject, "
            "or practice something you've learned."
        )

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_input = st.chat_input(
        "Ask your AI tutor anything..."
    )

    if user_input:
        st.session_state.questions += 1
        st.session_state.topics.add(subject)

        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):

            if not api_key:
                st.warning(
                    "Enter your Gemini API key in the sidebar."
                )

            else:
                try:
                    client = genai.Client(api_key=api_key)

                    instructions = f"""
You are LearnMate AI, an educational tutor.

Your mission is to help students understand fundamentals,
not simply give them answers.

Student level: {grade}
Subject: {subject}
Learning mode: {mode}

TEACHING RULES:

1. Explain concepts clearly and step by step.
2. Use relatable examples.
3. Explain WHY an answer works.
4. Encourage independent thinking.
5. Give hints before revealing answers.
6. Correct mistakes respectfully.
7. Ask questions to check understanding.

MODE INSTRUCTIONS:

Teach Me:
Explain the concept from its fundamentals.

Give Me a Hint:
Give a helpful hint without revealing the answer.

Practice Quiz:
Ask one question at a time and wait for an answer.
After the student responds, explain their result.

Check My Understanding:
Ask questions to discover what the student understands.
Do not immediately give a full lesson.

IMPORTANT:
You are a tutor, not an answer-generating machine.
Help students become independent learners.
"""

                    history = []

                    for msg in st.session_state.messages[:-1]:
                        history.append(
                            types.Content(
                                role="user" if msg["role"] == "user" else "model",
                                parts=[
                                    types.Part.from_text(
                                        text=msg["content"]
                                    )
                                ]
                            )
                        )

                    history.append(
                        types.Content(
                            role="user",
                            parts=[
                                types.Part.from_text(
                                    text=user_input
                                )
                            ]
                        )
                    )

                    with st.spinner("Your tutor is thinking..."):
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=history,
                            config=types.GenerateContentConfig(
                                system_instruction=instructions,
                                temperature=0.7,
                                max_output_tokens=1200
                            )
                        )

                    answer = response.text

                    if answer:
                        st.markdown(answer)

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": answer
                        })
                    else:
                        st.error("No response received. Try again.")

                except Exception as e:
                    st.error("Something went wrong.")
                    st.caption(str(e))
