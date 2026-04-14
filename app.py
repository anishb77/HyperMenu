from logic import get_school_data, get_school_list, get_menu_for_school, get_food_items, menu_filter
import streamlit as st
from copy import deepcopy

#Disclaimer! I know zero web dev; AI guided me with most of the streamlit itself. Sorry!
#I will try my best to learn more about web dev so that I can be more independent and make higher quality projects.
#For now though, you're stuck with this!

st.set_page_config(page_title="HyperMENU", layout="wide", page_icon="⚡")

custom_font = "Orbitron"

st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family={custom_font}:wght@400;700&family=Inter:wght@400;600&display=swap');

    [data-testid="stHeaderActionElements"] {{
        display: none !important;
    }}

    .stApp {{
        background: linear-gradient(180deg, #151b26 0%, #000000 100%);
    }}
    
    [data-testid="stSidebar"] {{
        background-color: #0b0e14 !important;
        border-right: 1px solid rgba(0, 55, 255, 0.1);
    }}
    
    [data-testid="stSidebar"], [data-testid="stSidebarNav"], button, select, label {{
        font-family: 'Inter', sans-serif !important;
    }}

    
    h1, h2, h3, [data-testid="stHeader"] {{
        font-family: '{custom_font}', sans-serif !important;
    }}

    
    [data-testid="sidebar-user-defined-container"] svg, 
    [data-testid="stSidebar"] button svg {{
        display: block !important;
    }}
    
    
    .st-emotion-cache-6qob1r {{
        font-size: 0px !important;
    }}
    
    
    </style>
    """, unsafe_allow_html=True)

st.title("HyperMENU: Your CMS Lunch Optimizer")
st.write("Find the best meals this week, all based on your nutrition goals.")
st.write("Sodium is counted in milligrams, while protein and fat are in grams.")

st.info("Using the arrow in the top left corner, open the sidebar on the left to choose your school and set nutrition filters! (Depending on your device, this may already be open)", icon="🚀")

with st.sidebar:
    st.header("Select Your School")
    school_names = sorted(get_school_list())
    selected_school = st.selectbox("School", options=school_names)

    st.header("Filter by Metrics")
    available_metrics = ["Calories", "Protein", "Fat", "Sodium"]
    chosen_metrics = st.multiselect("Choose metrics to limit:", available_metrics)

    user_goals = {}
    for metric in chosen_metrics:
        st.write(f"---")
        if metric == "Sodium":
            max_val, default_range = 1000, (0, 500)
        elif metric == "Calories":
            max_val, default_range = 1500, (0, 600)
        else:
            max_val, default_range = 100, (10, 100)

        low, high = st.slider(f"Range for {metric}", 0, max_val, default_range)
        user_goals[metric.lower()] = [low, high]

    st.divider()
    st.write("Help improve HyperMenu!")
    st.link_button("Give Feedback", "https://forms.gle/2EycjgeLpoKW8RKDA", use_container_width=True)

if st.button("Find Meals!"):
    with st.spinner("Fetching menu..."):
        raw_menu = get_menu_for_school(selected_school)

        if isinstance(raw_menu, dict):
            organized_menu = get_food_items(raw_menu)
            filtered_menu = menu_filter(deepcopy(organized_menu), user_goals)

            days = list(filtered_menu.keys())

            if not days:
                st.warning("No menu data found for this school.")
            else:
                # Create the tabs (e.g., Monday, Tuesday...)
                tabs = st.tabs(days)

                for i, day in enumerate(days):
                    with tabs[i]:
                        items = filtered_menu[day]

                        if not items:
                            st.info(f"No meals match your filters for this day.")
                        else:
                            for food, info in items.items():
                                with st.container(border=True):
                                    st.subheader(food)

                                    if info.get('icons'):
                                        st.caption(f"TAGS: {', '.join(info['icons'])}")

                                    if not chosen_metrics:
                                        st.write("No filters active. Showing all items.")
                                    else:
                                        cols = st.columns(len(chosen_metrics))
                                        for j, m in enumerate(chosen_metrics):
                                            val = "N/A"
                                            nutrition_data = info.get("nutrition", {})
                                            for key in nutrition_data.keys():
                                                if m.lower().strip() in key.lower().strip():
                                                    val = nutrition_data[key]
                                                    break

                                            cols[j].metric(m, f"{val}")
        else:
            st.error("Could not find a lunch menu for this school. Try another!")