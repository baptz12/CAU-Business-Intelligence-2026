import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

from src.data_processing import process_survey_data, generate_macro_benchmark
from src.analysis import run_clustering

st.set_page_config(page_title="GlobalStream BI Dashboard", layout="wide", page_icon="🎬")

if not os.path.exists("data/clustered_streaming_data.csv"):
    generate_macro_benchmark()
    run_clustering()

df_macro = pd.read_csv("data/clustered_streaming_data.csv")
survey_df = process_survey_data()

st.title("🎬 GlobalStream: Cross-Country Streaming Analytics")
st.markdown("**Business Intelligence Platform for International Content Strategy**")

tab1, tab2, tab3 = st.tabs(["🌍 World Explorer", "🔄 Country Matcher", "📋 Survey Ground Truth"])

with tab1:
    st.subheader("Global Taste Clusters & Streaming Habits")
    colA, colB = st.columns([2, 1])
    
    with colA:
        fig_map = px.choropleth(
            df_macro,
            locations="country",
            locationmode="country names",
            color="cluster_name",
            hover_name="country",
            hover_data=["avg_weekly_hours", "foreign_content_share_pct"],
            title="Country Cultural Clusters (K-Means)",
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig_map.update_layout(margin=dict(l=0, r=0, t=40, b=0))
        st.plotly_chart(fig_map, use_container_width=True)
        
    with colB:
        selected_country = st.selectbox("Select a Country to Inspect:", df_macro["country"].unique())
        country_data = df_macro[df_macro["country"] == selected_country].iloc[0]
        
        st.metric("Avg Weekly Watch Time", f"{country_data['avg_weekly_hours']} Hours")
        st.metric("Foreign Content Share", f"{country_data['foreign_content_share_pct']}%")
        st.metric("Cluster Category", country_data["cluster_name"])
        
        # Genre breakdown pie
        genres = ["Action", "Comedy", "Drama", "Sci-Fi", "Anime"]
        shares = [
            country_data["action_pct"], country_data["comedy_pct"],
            country_data["drama_pct"], country_data["scifi_pct"], country_data["anime_pct"]
        ]
        fig_pie = px.pie(values=shares, names=genres, title=f"Genre Share in {selected_country}")
        st.plotly_chart(fig_pie, use_container_width=True)

with tab2:
    st.subheader("Bilateral Cultural Comparison (Decision Support)")
    st.write("Compare two markets to identify catalog syndication opportunities.")
    
    col1, col2 = st.columns(2)
    c1 = col1.selectbox("Country 1", df_macro["country"].unique(), index=0)
    c2 = col2.selectbox("Country 2", df_macro["country"].unique(), index=2)
    
    row1 = df_macro[df_macro["country"] == c1].iloc[0]
    row2 = df_macro[df_macro["country"] == c2].iloc[0]
    
    genres = ["action_pct", "comedy_pct", "drama_pct", "scifi_pct", "anime_pct"]
    clean_genres = ["Action", "Comedy", "Drama", "Sci-Fi", "Anime"]
    
    fig_comp = go.Figure()
    fig_comp.add_trace(go.Bar(name=c1, x=clean_genres, y=[row1[g] for g in genres], marker_color="#2563eb"))
    fig_comp.add_trace(go.Bar(name=c2, x=clean_genres, y=[row2[g] for g in genres], marker_color="#10b981"))
    fig_comp.update_layout(barmode="group", title=f"Genre Preference Comparison: {c1} vs {c2}")
    st.plotly_chart(fig_comp, use_container_width=True)
    
    diff = sum([abs(row1[g] - row2[g]) for g in genres])
    similarity = max(0, 100 - diff)
    st.info(f"💡 **Cultural Taste Compatibility Score:** **{similarity:.1f}%**")

with tab3:
    st.subheader("Field Survey Empirical Findings (Google Forms)")
    st.write("Responses collected from international students (France, Denmark, Korea, China).")
    
    c_left, c_right = st.columns(2)
    with c_left:
        disc_counts = survey_df["discovery_channel"].str.split(";").explode().value_counts()
        fig_disc = px.bar(
            x=disc_counts.values,
            y=disc_counts.index,
            orientation="h",
            title="How Audiences Discover Foreign Content",
            labels={"x": "Count", "y": "Discovery Channel"}
        )
        st.plotly_chart(fig_disc, use_container_width=True)
        
    with c_right:
        sub_counts = survey_df["subtitle_preference"].value_counts()
        fig_sub = px.pie(
            names=sub_counts.index,
            values=sub_counts.values,
            title="Subtitle vs Dubbing Preferences"
        )
        st.plotly_chart(fig_sub, use_container_width=True)
        
    st.dataframe(survey_df[["country", "watch_hours_category", "subtitle_preference", "cultural_influence_score"]])