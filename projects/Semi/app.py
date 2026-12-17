import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

from src.data_processing import process_survey_data, process_official_netflix_data

st.set_page_config(page_title="GlobalStream Analytics", layout="wide")

if not os.path.exists("data/netflix_country_summary.csv"):
    process_official_netflix_data()

netflix_df = pd.read_csv("data/netflix_country_summary.csv")
survey_df = process_survey_data()

all_available_countries = sorted(netflix_df["country_name"].unique())

st.title("GlobalStream: Cross-Country Streaming Intelligence")
st.markdown("Business Intelligence Platform for International Content Strategy and Global Diffusion")

tab1, tab2, tab3, tab4 = st.tabs([
    "Level 1: Single Country Inspector", 
    "Level 2: Bilateral Country Matcher", 
    "Audience Survey Ground Truth",
    "Level 3: Global Content Diffusion"
])

with tab1:
    st.subheader("Level 1: National Viewing Profile (Single Country Analysis)")
    
    selected_country = st.selectbox("Select Country to Inspect:", all_available_countries, index=all_available_countries.index("France") if "France" in all_available_countries else 0)
    category_filter = st.radio("Content Category:", ["All", "Films", "TV"], horizontal=True)
    
    country_data = netflix_df[netflix_df["country_name"] == selected_country]
    
    filtered = country_data.copy()
    if category_filter != "All":
        filtered = filtered[filtered["category"] == category_filter]
        
    top_shows = filtered.sort_values(by="weeks_in_top10", ascending=False).head(10)
    
    total_titles = len(filtered)
    longest_hit_weeks = filtered["weeks_in_top10"].max() if total_titles > 0 else 0
    longest_hit_title = filtered.loc[filtered["weeks_in_top10"].idxmax(), "show_title"] if total_titles > 0 else "N/A"
    avg_weeks = round(filtered["weeks_in_top10"].mean(), 1) if total_titles > 0 else 0
    
    format_counts = country_data["category"].value_counts()
    tv_share = round((format_counts.get("TV", 0) / len(country_data)) * 100, 1) if len(country_data) > 0 else 0
    
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Unique Titles Analyzed", total_titles)
    m2.metric("Longest Running Hit", f"{longest_hit_weeks} Wks", help=longest_hit_title)
    m3.metric("Average Lifespan in Top 10", f"{avg_weeks} Wks")
    m4.metric("TV Series Share (Overall)", f"{tv_share}%")

    col_left, col_right = st.columns([2, 1])
    
    with col_left:
        st.markdown(f"Top 10 Most Enduring Titles in {selected_country} (Cumulative Weeks in Top 10):")
        fig_bar = px.bar(
            top_shows,
            x="weeks_in_top10",
            y="show_title",
            orientation="h",
            color="category",
            color_discrete_map={"Films": "#2563eb", "TV": "#10b981"},
            labels={"weeks_in_top10": "Weeks in Top 10", "show_title": "Title", "category": "Format"}
        )
        fig_bar.update_layout(yaxis=dict(autorange="reversed"), margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_bar, use_container_width=True)

    with col_right:
        st.markdown(f"Format Consumption Split in {selected_country}:")
        fig_pie = px.pie(
            names=format_counts.index,
            values=format_counts.values,
            hole=0.4,
            color=format_counts.index,
            color_discrete_map={"Films": "#2563eb", "TV": "#10b981"}
        )
        fig_pie.update_layout(margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_pie, use_container_width=True)

    st.markdown(f"Hit Longevity Distribution in {selected_country}:")
    fig_hist = px.histogram(
        filtered,
        x="weeks_in_top10",
        nbins=20,
        labels={"weeks_in_top10": "Cumulative Weeks in Top 10"},
        color_discrete_sequence=["#2563eb"]
    )
    fig_hist.update_layout(margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig_hist, use_container_width=True)

with tab2:
    st.subheader("Level 2: Bilateral Taste Similarity (Country vs Country)")
    st.write("Measures the catalog overlap of popular hits between two national markets.")
    
    colA, colB = st.columns(2)
    default_c1 = all_available_countries.index("France") if "France" in all_available_countries else 0
    default_c2 = all_available_countries.index("Switzerland") if "Switzerland" in all_available_countries else (1 if len(all_available_countries) > 1 else 0)
    
    c1 = colA.selectbox("Select Country 1:", all_available_countries, index=default_c1)
    c2 = colB.selectbox("Select Country 2:", all_available_countries, index=default_c2)
    
    df1 = netflix_df[netflix_df["country_name"] == c1]
    df2 = netflix_df[netflix_df["country_name"] == c2]
    
    s1 = set(df1["show_title"])
    s2 = set(df2["show_title"])
    
    shared_shows = sorted(list(s1.intersection(s2)))
    union_shows = s1.union(s2)
    
    similarity_score = round((len(shared_shows) / len(union_shows)) * 100, 1) if len(union_shows) > 0 else 0
    
    col_metric1, col_metric2, col_metric3 = st.columns(3)
    col_metric1.metric(f"Total Hits in {c1}", len(s1))
    col_metric2.metric(f"Total Hits in {c2}", len(s2))
    col_metric3.metric("Shared Common Hits", len(shared_shows))
    
    col_vis1, col_vis2 = st.columns([1, 2])
    
    with col_vis1:
        st.markdown("Cultural Overlap Gauge:")
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number",
            value=similarity_score,
            number={"suffix": "%"},
            title={"text": "Taste Similarity"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#2563eb"},
                "steps": [
                    {"range": [0, 30], "color": "#f1f5f9"},
                    {"range": [30, 60], "color": "#cbd5e1"},
                    {"range": [60, 100], "color": "#93c5fd"}
                ]
            }
        ))
        fig_gauge.update_layout(height=280, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_gauge, use_container_width=True)
        
    with col_vis2:
        st.markdown(f"Top 10 Shared Hits Comparison (Weeks in Top 10 in {c1} vs {c2}):")
        if shared_shows:
            top_shared_names = df1[df1["show_title"].isin(shared_shows)].sort_values(by="weeks_in_top10", ascending=False)["show_title"].head(10).tolist()
            
            comp_data = []
            for t in top_shared_names:
                w1 = df1[df1["show_title"] == t]["weeks_in_top10"].values[0] if not df1[df1["show_title"] == t].empty else 0
                w2 = df2[df2["show_title"] == t]["weeks_in_top10"].values[0] if not df2[df2["show_title"] == t].empty else 0
                comp_data.append({"Title": t, "Weeks": w1, "Country": c1})
                comp_data.append({"Title": t, "Weeks": w2, "Country": c2})
                
            comp_df = pd.DataFrame(comp_data)
            
            fig_comp = px.bar(
                comp_df,
                x="Weeks",
                y="Title",
                color="Country",
                barmode="group",
                orientation="h",
                color_discrete_map={c1: "#2563eb", c2: "#10b981"},
                labels={"Weeks": "Weeks in Top 10", "Title": "Shared Show"}
            )
            fig_comp.update_layout(yaxis=dict(autorange="reversed"), height=300, margin=dict(l=0, r=0, t=10, b=0))
            st.plotly_chart(fig_comp, use_container_width=True)
        else:
            st.info("No common titles found between these two countries in the Top 10 records.")

with tab3:
    st.subheader("Field Survey Ground Truth (Chung-Ang University Sample)")
    st.write("Explains how international students discover and consume foreign streaming content.")
    
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        disc_counts = survey_df["discovery_channel"].str.split(";").explode().value_counts()
        fig_disc = px.bar(
            x=disc_counts.values,
            y=disc_counts.index,
            orientation="h",
            title="Discovery Channels for Foreign Content",
            labels={"x": "Count", "y": "Channel"},
            color_discrete_sequence=["#2563eb"]
        )
        st.plotly_chart(fig_disc, use_container_width=True)
        
    with col_s2:
        sub_counts = survey_df["subtitle_preference"].value_counts()
        fig_sub = px.pie(
            names=sub_counts.index,
            values=sub_counts.values,
            title="Viewing Preferences (Subtitles vs Dubbing)"
        )
        st.plotly_chart(fig_sub, use_container_width=True)

with tab4:
    st.subheader("Level 3: Global Content Diffusion (Country to World)")
    st.write("Analyzes cross-border reach and tracks how individual titles travel across international markets.")

    global_diffusion = netflix_df.groupby("show_title").agg(
        countries_count=("country_name", "nunique"),
        total_weeks_worldwide=("weeks_in_top10", "sum"),
        category=("category", "first")
    ).reset_index()

    top_global_hits = global_diffusion.sort_values(by=["countries_count", "total_weeks_worldwide"], ascending=False).head(10)

    col_g1, col_g2 = st.columns([1, 1])

    with col_g1:
        st.markdown("Top 10 Universal Hits (Ranked by Number of Countries Reached):")
        fig_global = px.bar(
            top_global_hits,
            x="countries_count",
            y="show_title",
            orientation="h",
            color="category",
            color_discrete_map={"Films": "#2563eb", "TV": "#10b981"},
            labels={"countries_count": "Countries in Top 10", "show_title": "Title"}
        )
        fig_global.update_layout(yaxis=dict(autorange="reversed"), margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_global, use_container_width=True)

    with col_g2:
        st.markdown("Track Global Footprint for Any Title:")
        all_titles = sorted(netflix_df["show_title"].unique())
        selected_title = st.selectbox("Select Title:", all_titles, index=0)
        
        title_footprint = netflix_df[netflix_df["show_title"] == selected_title].sort_values(by="weeks_in_top10", ascending=False)
        
        st.metric(f"Countries Reached by '{selected_title}'", len(title_footprint))
        
        fig_footprint = px.bar(
            title_footprint,
            x="country_name",
            y="weeks_in_top10",
            labels={"country_name": "Country", "weeks_in_top10": "Weeks in Top 10"},
            color="weeks_in_top10",
            color_continuous_scale="Blues"
        )
        fig_footprint.update_layout(margin=dict(l=0, r=0, t=30, b=0))
        st.plotly_chart(fig_footprint, use_container_width=True)