import json
from datetime import datetime
import requests
import streamlit as st

#Recommended by AI to bypass bot security
headers = {"User-Agent": "Lunch Optimizer Student Project (contact: anishboddu7@gmail.com)"}

@st.cache_data(ttl=3600)
def get_school_data():
    schools_data = requests.get("https://cms.api.nutrislice.com/menu/api/schools/", headers=headers).json()
    return schools_data

def get_school_list():
    schools_data = get_school_data()
    schools_list = [school["name"] for school in schools_data]
    return schools_list

@st.cache_data(ttl=3600) #This apparently avoids sending multiple API requests whenever a user interacts by just caching the data
def get_menu_for_school(school_name):
    schools_data = get_school_data()
    target_school = ""

    for school in schools_data:
        if school_name.lower().strip() in school["name"].lower().strip():
            target_school = school
            break

    if target_school == "":
        return "None"

    school_slug = target_school["slug"]
    lunch_slug = ""
    for menu in target_school.get("active_menu_types", ["Not Found"]):
        if "lunch" in menu["name"].lower():
            lunch_slug = menu["slug"]
            break

    if lunch_slug == "":
        return "Lunch menu not found for this school."

    today = datetime.now()
    year, month, day = today.year, today.strftime("%m"), today.strftime("%d") #datetime's kinda weird but I guess it's useful

    url = f"https://cms.api.nutrislice.com/menu/api/weeks/school/{school_slug}/menu-type/{lunch_slug}/{year}/{month}/{day}/"

    response = requests.get(url, headers=headers)

    if response.status_code == 200:
        return response.json()
    else:
        return response.error

def get_food_items(school_menu):
    menu_days = school_menu["days"][1:-1]
    organized_foods = {}
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    index = 0
    for day in menu_days:

        if index >= len(days):
            break

        organized_foods[days[index]] = {}
        for item in day["menu_items"]:
            if item.get("food"):
                name = item["food"]["name"]
                icons = item["food"]["icons"].get("food_icons", [])
                cleaned_icons = []

                for icon in icons:
                    for key in icon:
                        if "name" in key.lower().strip():
                            cleaned_icons.append(icon[key])
                            break

                organized_foods[days[index]][item["food"]["name"]] = {"nutrition": item["food"]["rounded_nutrition_info"],
                                                                      "protein": item["food"]["rounded_nutrition_info"].get('g_protein', 0),
                                                                      "calories": item["food"]["rounded_nutrition_info"].get('calories', 0),
                                                                      "icons": cleaned_icons
                                                                      }


        index += 1

    return organized_foods #HIERARCHY: Day, Food_Item, Attribute

def menu_filter(organized_menu, nutrition_ranges = {"calories": [0, 500], "protein": [10, 1000]}):
    for day in organized_menu:
        food = list(organized_menu[day].keys())

        for food_item in food:
            food_data = organized_menu[day][food_item]
            full_nutrition_stats = food_data.get("nutrition", {})
            keep_item = True

            for range_key, food_range in nutrition_ranges.items():
                for label, amount in full_nutrition_stats.items():
                    if range_key.lower().strip() in label.lower().strip():
                        if not (food_range[0] <= amount <= food_range[1]):
                            keep_item = False
                        break

                if not keep_item:
                    break

            if not keep_item:
                organized_menu[day].pop(food_item)

    return organized_menu