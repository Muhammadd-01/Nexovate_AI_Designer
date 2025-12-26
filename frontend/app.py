"""
Nexovate Creative AI - Streamlit Dashboard

A simple but powerful interface for generating creative content.
"""
import streamlit as st
import requests
import json

# Configuration
API_URL = "http://localhost:8000"

# Page config
st.set_page_config(
    page_title="Nexovate Creative AI",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #0A0A0A 0%, #1E3A5F 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        color: #00B4D8;
        margin: 0;
    }
    .main-header p {
        color: #90E0EF;
        margin: 0;
    }
    .stButton>button {
        background: linear-gradient(90deg, #00B4D8 0%, #1E3A5F 100%);
        color: white;
        border: none;
        padding: 0.75rem 2rem;
        font-weight: bold;
    }
    .result-card {
        background: #1a1a2e;
        border: 1px solid #1E3A5F;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    .scene-card {
        background: #0f0f1a;
        border-left: 3px solid #00B4D8;
        padding: 1rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🧠 Nexovate Creative AI</h1>
    <p>Generate branded social media content with AI-powered intelligence</p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    include_assets = st.checkbox("Include Asset Guidance", value=True, 
                                  help="Generate Stable Diffusion prompts and Figma specs")
    
    st.divider()
    
    st.header("📊 Quick Stats")
    
    # Try to get pattern count
    try:
        response = requests.get(f"{API_URL}/patterns", timeout=2)
        if response.status_code == 200:
            data = response.json()
            st.metric("Total Patterns", data['total_patterns'])
            st.metric("Categories", len(data['categories']))
    except:
        st.warning("API not connected. Start the backend server.")
    
    st.divider()
    
    st.header("🎯 Example Prompts")
    examples = [
        "Create an Instagram reel for AI chatbot for real estate",
        "Make a carousel about AI automation benefits",
        "Design a Twitter post for AI analytics launch",
        "Create a Facebook video for healthcare AI"
    ]
    
    for example in examples:
        if st.button(f"📝 {example[:40]}...", key=example):
            st.session_state.prompt = example

# Main content area
col1, col2 = st.columns([1, 1])

with col1:
    st.header("📝 Create Content")
    
    # Input
    prompt = st.text_area(
        "What do you want to create?",
        value=st.session_state.get('prompt', ''),
        height=100,
        placeholder="Example: Create an Instagram reel for Nexovate's AI chatbot service for real estate agents"
    )
    
    generate_btn = st.button("🚀 Generate Content", type="primary", use_container_width=True)

with col2:
    st.header("ℹ️ How It Works")
    
    st.info("""
    **The system processes your request through 5 modules:**
    
    1. 🎯 **Intent Layer** - Understands what you want
    2. 🧠 **Brand Brain** - Ensures brand compliance  
    3. 🎨 **Pattern Engine** - Finds effective content structures
    4. ✍️ **Generator** - Creates the actual content
    5. 🖼️ **Asset Guidance** - Produces visual specifications
    """)

# Generate content
if generate_btn and prompt:
    with st.spinner("🧠 Processing your request..."):
        try:
            response = requests.post(
                f"{API_URL}/generate",
                json={"prompt": prompt, "include_asset_guidance": include_assets},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Success message
                st.success("✅ Content generated successfully!")
                
                # Processing info
                with st.expander("📊 Processing Details", expanded=True):
                    intent = result['intent']
                    info = result['processing_info']
                    
                    col1, col2, col3 = st.columns(3)
                    col1.metric("Platform", intent['platform'].upper())
                    col2.metric("Format", intent['format_type'].upper())
                    col3.metric("Brand Score", f"{info['brand_compliance_score']:.0%}")
                    
                    st.write("**Modules Activated:**", ", ".join([m for m in info['modules_activated'] if m]))
                    st.write("**Patterns Matched:**", info['patterns_matched'])
                    
                    if intent.get('industry'):
                        st.write("**Industry:**", intent['industry'])
                    if intent.get('service'):
                        st.write("**Service:**", intent['service'])
                
                # Main content
                content = result['content']
                
                st.header("📱 Generated Content")
                
                # Visual Layout
                with st.expander("🎬 Visual Layout", expanded=True):
                    layout = content['visual_layout']
                    
                    st.write(f"**Aspect Ratio:** {layout['aspect_ratio']}")
                    if layout.get('duration'):
                        st.write(f"**Duration:** {layout['duration']}")
                    
                    if layout.get('scenes'):
                        st.subheader("Scene Breakdown")
                        for scene in layout['scenes']:
                            st.markdown(f"""
                            <div class="scene-card">
                                <strong>Scene {scene['scene_number']}</strong> ({scene['time_range']}) - {scene['purpose']}<br>
                                <em>Visual:</em> {scene['visual_description']}<br>
                                <em>Text:</em> {scene.get('text_overlay', 'None')}<br>
                                <em>Audio:</em> {scene.get('audio_suggestion', 'None')}
                            </div>
                            """, unsafe_allow_html=True)
                    elif layout.get('layout_description'):
                        st.write(layout['layout_description'])
                
                # Caption
                with st.expander("✍️ Caption", expanded=True):
                    st.text_area("Copy this caption:", content['caption'], height=200)
                
                # CTA & Hashtags
                col1, col2 = st.columns(2)
                
                with col1:
                    with st.expander("🎯 Call to Action", expanded=True):
                        st.write(f"**CTA:** {content['cta']}")
                        st.write(f"**Psychological Trigger:** {content['psychological_trigger']}")
                
                with col2:
                    with st.expander("#️⃣ Hashtags", expanded=True):
                        hashtags = " ".join(content['hashtags'])
                        st.code(hashtags)
                
                # Patterns Used
                with st.expander("🎨 Patterns Applied"):
                    for pattern in content['patterns_used']:
                        st.write(f"• {pattern}")
                
                # Brand Compliance
                compliance = content['brand_compliance']
                if not compliance['is_valid']:
                    with st.expander("⚠️ Brand Compliance Issues", expanded=True):
                        for violation in compliance['violations']:
                            st.warning(violation)
                
                # Improvement Suggestions
                if content['improvement_suggestions']:
                    with st.expander("💡 Improvement Suggestions"):
                        for suggestion in content['improvement_suggestions']:
                            st.info(f"• {suggestion}")
                
                # Asset Guidance
                if result.get('asset_guidance'):
                    st.header("🖼️ Asset Creation Guidance")
                    
                    assets = result['asset_guidance']
                    
                    # SD Prompts
                    if assets.get('image_prompts'):
                        with st.expander("🎨 Stable Diffusion Prompts", expanded=True):
                            for i, prompt_data in enumerate(assets['image_prompts'], 1):
                                st.subheader(f"Scene {i}")
                                
                                st.text_area(
                                    f"Positive Prompt (Scene {i})", 
                                    prompt_data['positive'],
                                    height=100,
                                    key=f"pos_{i}"
                                )
                                
                                st.text_area(
                                    f"Negative Prompt (Scene {i})",
                                    prompt_data['negative'],
                                    height=80,
                                    key=f"neg_{i}"
                                )
                                
                                st.write(f"**Model:** {prompt_data['recommended_model']}")
                                st.write(f"**Size:** {prompt_data['size']} | **Steps:** {prompt_data['steps']} | **CFG:** {prompt_data['cfg_scale']}")
                                st.divider()
                    
                    # Figma Spec
                    if assets.get('figma_spec'):
                        with st.expander("📐 Figma Specification"):
                            spec = assets['figma_spec']
                            st.write(f"**Canvas Size:** {spec['canvas_size']}")
                            st.json(spec['layers'])
                    
                    # Video Guidelines
                    if assets.get('video_guidelines'):
                        with st.expander("🎬 Video Editing Guidelines"):
                            video = assets['video_guidelines']
                            st.write(f"**Recommended Tool:** {video['tool']}")
                            st.write("**Export Settings:**")
                            st.json(video['export_settings'])
                            st.write("**Scene Tips:**")
                            for tip in video['scene_tips']:
                                st.write(tip)
                
            else:
                st.error(f"Error: {response.json().get('detail', 'Unknown error')}")
                
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to API. Make sure the backend is running: `uvicorn app.main:app --reload`")
        except Exception as e:
            st.error(f"Error: {str(e)}")

# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #666;">
    <p>Nexovate Creative AI • Built with 100% free & open-source tools</p>
    <p>FastAPI • FAISS • Streamlit • Stable Diffusion • DaVinci Resolve</p>
</div>
""", unsafe_allow_html=True)
