# imports
import pandas as pd
import numpy as np
import re
import time
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier
import streamlit as st 
import pickle
from PIL import Image
from render_css import *
from render_html import *
from config import *
from app import *

# load model
pickle_in = open(model_path,"rb")
model=pickle.load(pickle_in)

# load preprocesser
preprocessor = pickle.load(open(preprocessor_path, "rb"))

def render_model_logic():   
    # REQUIRED INPUTS
    # The 'options' match the unique values from training and test data
    thallium = st.selectbox(
        "Thallium Stress Test", 
        options=["Select...", 3, 6, 7], 
        help="3 = normal; 6 = fixed defect; 7 = reversable defect"
    )

    chest_pain_type = st.selectbox(
        "Chest Pain Type", 
        options=["Select...", 1, 2, 3, 4], 
        help="1: typical angina, 2: atypical angina, 3: non-anginal pain, 4: asymptomatic"
    )

    exercise_angina = st.selectbox(
        "Exercise Induced Angina", 
        options=["Select...", 0, 1], 
        format_func=lambda x: "Yes" if x == 1 else ("No" if x == 0 else "Select..."),
    )

    slope_of_st = st.selectbox(
        "Slope of the Peak Exercise ST Segment", 
        options=["Select...", 1, 2, 3], 
        help="1: upsloping, 2: flat, 3: downsloping"
    )

    number_of_vessels_fluro = st.selectbox(
        "Number of Major Vessels Colored by Flourosopy", 
        options=["Select...", 0, 1, 2, 3]
    )
    
    sex = st.selectbox(
        "Gender",
        options=["Select...", 1, 0],
        format_func=lambda x: "Male" if x == 1 else ("Female" if x == 0 else "Select..."),
    )
    
    # handling defaults
    defaults = {
        'ekg_results': 0,
        'st_depression': 0.715859,
        'max_hr': 152.812229,
        'age': 54,
        'cholesterol': 245.005617,
        'bp': 130.503940
    }
    
    # OPTIONAL INPUTS
    with st.expander("Show Advanced Metrics (Optional)"):
        expander_help()

        # ekg_results - categorical
        col1, col2 = st.columns([3, 2]) # - splits the row into two unequal parts
        with col2:
            unk_ekg = st.checkbox("I don't know", key="unk_ekg")
        with col1:
            ekg_input = st.selectbox(
                "EKG Results", 
                options=["Select...", 0, 1, 2], 
                index=0, 
                disabled=unk_ekg,
                help="0: Normal, 1: ST-T wave abnormality, 2: Left ventricular hypertrophy"
            )
            
        ekg_results = defaults['ekg_results'] if (unk_ekg or ekg_input == "Select...") else ekg_input
        
        # age - int
        col1, col2 = st.columns([3, 2])
        with col2:
            unk_age = st.checkbox("I don't know", key="unk_age")
        with col1:          
            age_input = st.number_input("Age", value=None, step=1, placeholder="Enter value...", disabled=unk_age)
        
        age = defaults['age'] if unk_age else age_input
        
        # st_depression - float
        col1, col2 = st.columns([3, 2])
        with col2:
            unk_st = st.checkbox("I don't know", key="unk_st")
        with col1:
            st_dep_input = st.number_input("ST Depression", placeholder="Enter value...", value=None, disabled=unk_st)                      
        st_depression = defaults['st_depression'] if unk_st else st_dep_input
        
        # max_hr - num
        col1, col2 = st.columns([3, 2])
        with col2:
            unk_hr = st.checkbox("I don't know", key="unk_hr")
        with col1:
            max_hr_input = st.number_input("Max Heart Rate", placeholder="Enter value...", value=None, disabled=unk_hr, step=1)            
        max_hr = defaults['max_hr'] if unk_hr else max_hr_input

        # cholesterol - int
        col1, col2 = st.columns([3, 2])
        with col2:
            unk_chol = st.checkbox("I don't know", key="unk_chol")
        with col1:
            chol_input = st.number_input("Cholesterol", placeholder="Enter value...", value=None,step=1, disabled=unk_chol)
        cholesterol = defaults['cholesterol'] if unk_chol else chol_input

        # bp - int
        col1, col2 = st.columns([3, 2])
        with col2:
            unk_bp = st.checkbox("I don't know", key="unk_bp")
        with col1:
            bp_input = st.number_input("Resting BP", placeholder="Enter value...", value=None,step=1, disabled=unk_bp)            
        bp = defaults['bp'] if unk_bp else bp_input
    
                
    # VALIDATION & PREDICTION
    if st.button("Predict"):
        # assume evrything is ok
        is_valid = True
        
        # map names actual UI variables
        input_map = {
            'Thallium': thallium,
            'Chest Pain Type': chest_pain_type,
            'Exercise Angina': exercise_angina,
            'Slope of ST': slope_of_st,
            'Number of Vessels': number_of_vessels_fluro,
            'Gender': sex
        }        
                
        # check every field
        for label, value in input_map.items():
            if value == "Select...":
                st.error(f"**Please select a value for {label}!**")
                is_valid = False  # if even one is missing, we stop 
                break     
        
        # advanced validation for values out of range
        if age is not None and (age < 1 or age > 120):
            st.error("Age must be between 1 and 120.")
            is_valid = False                
            
        elif st_depression is not None and (st_depression < 0.0 or st_depression > 6.2):
            st.error("ST Depression must be between 0.0 and 6.2.")
            is_valid = False
        
        elif max_hr is not None and (max_hr < 60 or max_hr > 220):
            st.error("Max Heart Rate must be between 60 and 220.")
            is_valid = False
        
        elif cholesterol is not None and (cholesterol < 100 or cholesterol > 600):
            st.error("Cholesterol must be between 100 and 600.")
            is_valid = False    
            
        elif bp is not None and (bp < 80 or bp > 200):
            st.error("Blood Pressure must be between 80 and 200.")
            is_valid = False
                
        # run the model if the flag is still True
        if is_valid:
                
            data_dict = {
            # ints: Swap if None or if 'unk' checkbox is True
            'age': int(defaults['age'] if (unk_age or age is None) else age),
            'bp': int(defaults['bp'] if (unk_bp or bp is None) else bp),
            'cholesterol': int(defaults['cholesterol'] if (unk_chol or cholesterol is None) else cholesterol),
            'max_hr': int(defaults['max_hr'] if (unk_hr or max_hr is None) else max_hr),
            'st_depression': float(defaults['st_depression'] if (unk_st or st_depression is None) else st_depression),
            
            # cat: Swap if "Select..." or if 'unk' checkbox is True
            'ekg_results': defaults['ekg_results'] if (unk_ekg or ekg_results == "Select...") else ekg_results,
            
            # required: These are already validated, so we use them directly
            'sex': int(sex),
            'chest_pain_type': chest_pain_type,
            'exercise_angina': int(exercise_angina),
            'slope_of_st': slope_of_st,
            'number_of_vessels_fluro': int(number_of_vessels_fluro),
            'thallium': thallium,
            'fbs_over_120': 0.079887, # wont be used for prediction
        }
            
            # Convert to DataFrame
            input_df = pd.DataFrame([data_dict])
            
            # Apply Categorical Dtypes
            cat_cols = ['chest_pain_type', 'ekg_results', 'slope_of_st', 'thallium']
            for col in cat_cols:
                input_df[col] = input_df[col].astype('category')            

            # transform 
            encoded_input = preprocessor.transform(input_df)

            predictors = ['onehot__thallium_3', 'onehot__thallium_7','onehot__chest_pain_type_4', 'remainder__exercise_angina', 'onehot__slope_of_st_1', 'remainder__number_of_vessels_fluro', 'remainder__sex', 'remainder__st_depression', 'onehot__chest_pain_type_3', 'onehot__ekg_results_2', 'remainder__max_hr', 'onehot__ekg_results_0', 'onehot__slope_of_st_2', 'onehot__chest_pain_type_2', 'remainder__age', 'onehot__chest_pain_type_1', 'remainder__cholesterol', 'remainder__bp', 'onehot__ekg_results_1']
            
            result=model.predict(encoded_input[predictors])
        
            if result[0] == 1:    
                st.error("Result: **Warning!** Patient is at a **higher risk** for heart disease.")
            else:
                st.success("Result: **Low Risk**, heart health looks strong.")
    

