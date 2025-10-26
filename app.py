import streamlit as st
import google.generativeai as genai
import os

# --- Page Configuration ---
st.set_page_config(
    page_title="Social Media Content Agent",
    page_icon="📢",
    layout="wide",
)

# --- Helper Function to get Gemini Response ---
def get_gemini_response(api_key, prompt):
    """
    Configures the Gemini API and generates content based on the prompt.
    """
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        # Handle specific API errors if needed
        if "API key not valid" in str(e):
            return "Error: The provided Gemini API key is not valid. Please check your key."
        return f"An error occurred: {e}"

# --- Prompt Engineering Function ---
def create_generation_prompt(platform, topic, tone):
    """
    Creates a detailed prompt for the Gemini model.
    """
    # Platform-specific instructions
    if platform == "LinkedIn":
        platform_instructions = "Format as a professional post. Use professional language, line breaks for readability, and a clear call-to-action."
    elif platform == "Twitter (X)":
        platform_instructions = "Keep it concise (under 280 characters). Emojis are good. Ask a question or make a bold statement to encourage engagement."
    elif platform == "Instagram":
        platform_instructions = "Write an engaging caption. The first line must be a strong hook. Use emojis and ask questions to drive comments. Assume this will accompany a visually appealing image or reel."
    else:
        platform_instructions = "Write a general-purpose social media post."

    prompt = f"""
    You are an expert Social Media Marketing Agent. Your task is to generate a complete content package for a social media post.

    **1. User Requirements:**
    * **Platform:** {platform}
    * **Topic/Idea:** "{topic}"
    * **Tone of Voice:** {tone}

    **2. Platform-Specific Guidelines:**
    {platform_instructions}

    **3. Your Deliverables (Required Format):**
    You must generate three distinct sections. Use the exact headers as shown below.

    ---
    **POST:**
    (Your generated post text for {platform} goes here)
    ---
    **HASHTAGS:**
    (Your list of 5-10 relevant hashtags, separated by spaces, e.g., #hashtag1 #hashtag2)
    ---
    **VISUAL IDEA:**
    (A creative idea for an accompanying visual. If it's an image, describe a prompt for an AI image generator. If it's a video, provide a very short 3-scene script or concept.)
    ---
    """
    return prompt

# --- Streamlit App UI ---
st.title("📢 Social Media Content Agent")
st.markdown("This agent helps you create platform-specific content, hashtags, and visual ideas.")

# --- Sidebar for API Key and Inputs ---
with st.sidebar:
    st.header("Configuration")
    
    # Get Gemini API Key
    # We use st.text_input with type="password" to hide the key
    gemini_api_key = st.text_input("Enter your Gemini API Key:", type="password")
    
    if not gemini_api_key:
        st.warning("Please enter your Gemini API Key to use the agent.")
        st.stop() # Stop execution if no key is provided

    st.markdown("---")
    st.header("Content Settings")
    
    platform = st.selectbox(
        "1. Choose a Platform:",
        ("LinkedIn", "Twitter (X)", "Instagram")
    )
    
    tone = st.selectbox(
        "2. Choose a Tone:",
        ("Professional", "Casual", "Funny", "Inspirational", "Persuasive")
    )
    
    topic = st.text_area(
        "3. What is your topic or idea?",
        "My idea is about the future of AI in software development."
    )

# --- Main Content Area ---
st.subheader("Your Content Generation Request")
st.markdown(f"**Platform:** {platform}  \n**Tone:** {tone}  \n**Topic:** {topic}")

if st.button("✨ Generate Content"):
    if not topic:
        st.error("Please provide a topic or idea.")
    else:
        with st.spinner("🤖 Agent is thinking..."):
            # 1. Create the detailed prompt
            full_prompt = create_generation_prompt(platform, topic, tone)
            
            # 2. Call the Gemini API
            response_text = get_gemini_response(gemini_api_key, full_prompt)
            
            # 3. Parse and Display the Output
            if "Error:" in response_text:
                st.error(response_text)
            else:
                try:
                    # Split the response based on the headers we defined
                    post = response_text.split("**POST:**")[1].split("**HASHTAGS:**")[0].strip()
                    hashtags = response_text.split("**HASHTAGS:**")[1].split("**VISUAL IDEA:**")[0].strip()
                    visual_idea = response_text.split("**VISUAL IDEA:**")[1].strip()
                    
                    st.success("Content Generated Successfully!")
                    
                    # Display the generated content
                    st.subheader("Generated Post")
                    st.text_area("Post Content", value=post, height=200)
                    
                    st.subheader("Suggested Hashtags")
                    st.code(hashtags)
                    
                    st.subheader("Suggested Visual Idea")
                    st.info(visual_idea)
                    
                except IndexError:
                    st.error("The AI response was not in the expected format. Please try again.")
                    st.text("Raw AI Output:")
                    st.code(response_text)