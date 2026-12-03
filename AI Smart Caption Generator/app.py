

import streamlit as st
import random
import re
import html

# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="AI Caption Generator",
    page_icon="✨",
    layout="wide"
)

# =====================================
# CUSTOM CSS
# =====================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #17152E, #302052, #542D78);
    color: white;
}

.main-title {
    text-align: center;
    font-size: 42px;
    font-weight: bold;
    color: #FFD166;
}

.subtitle {
    text-align: center;
    color: #EADCF8;
    font-size: 18px;
}

.caption-card {
    background: linear-gradient(120deg, #FFFFFF, #F3E8FF);
    padding: 22px;
    border-radius: 15px;
    margin: 15px 0;
    color: black !important;
}

.caption-card h3,
.caption-card p {
    color: black !important;
}

div[data-testid="stTextInput"] label {
    color: white !important;
    font-size: 18px !important;
    font-weight: bold !important;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #FFFFFF, #EADCF8);
}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] h1 {
    color: black !important;
    font-weight: bold !important;
}

.stTextInput input {
    background-color: white !important;
    color: black !important;
    border-radius: 8px !important;
}

.stSelectbox div[data-baseweb="select"] {
    background-color: white !important;
    color: black !important;
}

.stButton button {
    background: linear-gradient(90deg, #FF6B6B, #FF4D9D);
    color: white !important;
    border-radius: 12px;
    border: none;
    height: 45px;
    font-weight: bold;
    width: 100%;
}

.stButton button:hover {
    background: linear-gradient(90deg, #FF4D9D, #FFD166);
    color: black !important;
}

</style>
""", unsafe_allow_html=True)

# =====================================
# CAPTION GENERATION FUNCTION
# =====================================

def generate_caption(topic, style, platform, index):

    topic = topic.strip()

    templates = {

        "Creative": [
            f"✨ Discover the magic of {topic}! Every moment brings a new possibility.",
            f"🌈 Let your imagination explore the wonderful world of {topic}.",
            f"💫 A little creativity and a lot of {topic} can make every day special.",
            f"🚀 Think differently, dream bigger and celebrate {topic}!",
            f"🎨 Turning ordinary moments into extraordinary experiences with {topic}."
        ],

        "Professional": [
            f"{topic} represents an opportunity for growth, innovation and excellence.",
            f"Explore new possibilities and create meaningful results through {topic}.",
            f"Success begins with knowledge, dedication and a clear vision of {topic}.",
            f"Discover the value and opportunities that {topic} brings.",
            f"Building better outcomes through innovation and continuous improvement in {topic}."
        ],

        "Funny": [
            f"😂 My relationship with {topic}? Complicated but interesting!",
            f"🤣 They said be productive. I chose {topic} instead!",
            f"😎 Life is too short to take {topic} seriously all the time!",
            f"😂 Warning: Too much {topic} may cause uncontrollable excitement!",
            f"🤪 If {topic} is wrong, I don't want to be right!"
        ],

        "Motivational": [
            f"🌟 Believe in yourself and make your journey with {topic} extraordinary!",
            f"💪 Every small step towards {topic} takes you closer to success.",
            f"🔥 Dream big, work hard and never stop exploring {topic}.",
            f"✨ Your future is created by what you do today. Keep moving forward with {topic}!",
            f"🚀 Challenges are opportunities to grow. Keep believing in your {topic} journey!"
        ]
    }

    captions = templates[style]

    caption = captions[index % len(captions)]

    platform_tags = {
        "Instagram": "#Instagram #Explore #InstaDaily",
        "Facebook": "#Facebook #Community #Share",
        "LinkedIn": "#ProfessionalGrowth #Innovation #Career",
        "Twitter": "#Trending #Updates #SocialMedia"
    }

    words = re.findall(r"[a-zA-Z0-9]+", topic)

    hashtags = " ".join(
        "#" + word for word in words[:5]
    )

    caption += "\n\n" + hashtags
    caption += "\n" + platform_tags[platform]

    return caption


# =====================================
# MAIN TITLE
# =====================================

st.markdown(
    '<h1 class="main-title">✨ AI Caption Generator ✨</h1>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Generate creative captions for ANY topic instantly!</p>',
    unsafe_allow_html=True
)

st.write("")

# =====================================
# SIDEBAR SETTINGS
# =====================================

st.sidebar.title("⚙️ Caption Settings")

platform = st.sidebar.selectbox(
    "Choose Platform",
    ["Instagram", "Facebook", "LinkedIn", "Twitter"]
)

style = st.sidebar.selectbox(
    "Caption Style",
    ["Creative", "Professional", "Funny", "Motivational"]
)

number = st.sidebar.slider(
    "Number of Captions",
    1, 10, 5
)

# =====================================
# TOPIC INPUT
# =====================================

topic = st.text_input(
    "Enter Your Topic",
    placeholder="Example: AI, Nature, Travel, Education, Business..."
)

# =====================================
# GENERATE CAPTIONS
# =====================================

if st.button("✨ Generate Captions"):

    if topic.strip():

        st.subheader("🎯 Generated Captions")

        for i in range(number):

            result = generate_caption(
                topic,
                style,
                platform,
                i
            )

            safe_result = html.escape(result)

            st.markdown(
                f"""
                <div class="caption-card">
                    <h3>Caption {i+1}</h3>
                    <p style="white-space: pre-wrap;">
                        {safe_result}
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.code(result, language=None)

    else:
        st.warning("Please enter a topic first!")
