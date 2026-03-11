import streamlit as st 
import base64
import os
import datetime
from config import *

def render_instructions():
    # locate the hero image
    # check if strings are actually provided
    img_tag = ""

    try:
        # check if variables are defined and not empty/None
        if static_folder_path and hero_image_name:
            image_path = os.path.join(static_folder_path, hero_image_name)
            
            if os.path.exists(image_path):
                with open(image_path, "rb") as f:
                    data = base64.b64encode(f.read()).decode()
                
                img_tag = f'<img src="data:image/png;base64,{data}" class="hero-img">'
    except (NameError, TypeError, Exception):
        # If variables don't exist or logic fails, we fallback to an empty string
        img_tag = ""

    
    # Render HTML
    st.markdown(f"""    
        <div class="custom-navbar" style="">
            <h3 style="color:white;text-align:center;font-family: 'Montserrat', sans-serif;">{app_name}</h3>
        </div>           
        
        <div class="instruction-card">
            <p style="font-size: 0.9rem; color: #94a3b8; font-weight: 700;
            width: 90%;margin-left: auto;margin-right: auto;text-align: center; 
            ">
                {app_caution}
            </p><br>  
            {img_tag}         
            {app_use_instructions()}
        </div>
    """, unsafe_allow_html=True)

def app_use_instructions():
    active_steps = [s for s in app_instructions if s]
    
    # if no instructions defined, return nothing
    if not active_steps:
        return ""
        
    # header text
    html_output = """
        <p style="font-size: 0.9rem; color: #94a3b8; margin-bottom: 15px;">Follow these steps to get started quick and generate predictions.</p>"""

    # Dynamically generate the steps
    for i, step_text in enumerate(active_steps, 1):
        html_output += f"""
        <div class="step-container">
        <div class="step-number">{i}</div>
        <span class="step-text">{step_text}</span>
        </div>"""
        
    return html_output

def expander_help():
    st.markdown(
        """         
        <div class="prediction-text">
            A few more details will help predict this more accurately.
        </div>
        """, 
        unsafe_allow_html=True
    )

def footer():
    st.markdown(f"""   
    <div class="custom-footer">
        <div style="margin-top: 3px; ">
            © {datetime.datetime.now().year} by 
            <a href="{profile_url}" target="_blank" style="text-decoration:none;">
                <span class="footer-name">Erick Gathinji</span>
            </a><br>
            {title}<br>
            <a href="{profile_url}" target="_blank" style="text-decoration:none;">
                <span class="footer-name">Let's connect on LinkedIn!</span>
            </a>
        </div>
    </div>
    """, unsafe_allow_html=True)

