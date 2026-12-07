import os
import pandas as pd
import numpy as np

def clean_country_name(val):
    if pd.isna(val):
        return "Unknown"
    v = str(val).strip().lower()
    if "french" in v or "france" in v:
        return "France"
    elif "denmark" in v or "danish" in v:
        return "Denmark"
    elif "korea" in v:
        return "South Korea"
    elif "china" in v:
        return "China"
    return val.strip().title()

def process_survey_data(filepath="data/survey_responses.csv"):
    df = pd.read_csv(filepath)
    # Standardize column names
    col_mapping = {
        df.columns[1]: "country",
        df.columns[2]: "age_group",
        df.columns[3]: "platforms",
        df.columns[4]: "watch_hours_category",
        df.columns[5]: "favorite_genres",
        df.columns[6]: "foreign_watch_frequency",
        df.columns[7]: "foreign_content_origin",
        df.columns[8]: "subtitle_preference",
        df.columns[9]: "discovery_channel",
        df.columns[10]: "cultural_influence_score"
    }
    df = df.rename(columns=col_mapping)
    df["country"] = df["country"].apply(clean_country_name)
    df["cultural_influence_score"] = pd.to_numeric(df["cultural_influence_score"], errors="coerce").fillna(3)
    return df

def generate_macro_benchmark(filepath="data/global_streaming_data.csv"):
    """Génère le dataset macro sur 10 pays pour compléter l'analyse."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    countries = [
        "France", "Denmark", "South Korea", "China", "United States", 
        "Japan", "United Kingdom", "Spain", "Brazil", "Germany"
    ]
    data = []
    np.random.seed(42)
    for c in countries:
        action = np.random.randint(15, 35)
        comedy = np.random.randint(10, 30)
        drama = np.random.randint(15, 35)
        scifi = np.random.randint(10, 25)
        anime = np.random.randint(5, 30) if c in ["Japan", "France", "Denmark"] else np.random.randint(2, 12)
        weekly_hours = np.random.uniform(5.5, 12.0)
        foreign_share = np.random.randint(60, 95) if c not in ["United States"] else np.random.randint(20, 40)
        
        data.append({
            "country": c,
            "action_pct": action,
            "comedy_pct": comedy,
            "drama_pct": drama,
            "scifi_pct": scifi,
            "anime_pct": anime,
            "avg_weekly_hours": round(weekly_hours, 1),
            "foreign_content_share_pct": foreign_share,
            "primary_export_genre": "Drama/Thriller" if c == "South Korea" else ("Anime" if c == "Japan" else "Blockbuster")
        })
    df_macro = pd.DataFrame(data)
    df_macro.to_csv(filepath, index=False)
    print(f"Generated macro benchmark dataset at {filepath}")
    return df_macro

if __name__ == "__main__":
    survey_df = process_survey_data()
    print("Survey data cleaned successfully:")
    print(survey_df[["country", "watch_hours_category", "cultural_influence_score"]].head())
    generate_macro_benchmark()