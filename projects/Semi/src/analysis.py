import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
import networkx as nx

def run_clustering():
    df_macro = pd.read_csv("data/global_streaming_data.csv")
    features = ["action_pct", "comedy_pct", "drama_pct", "scifi_pct", "anime_pct", "foreign_content_share_pct"]
    X = df_macro[features]
    
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    df_macro["cluster"] = kmeans.fit_predict(X)
    
    cluster_names = {
        0: "Anime & Sci-Fi Enthusiasts",
        1: "Drama & Local Story Lovers",
        2: "Mainstream Blockbuster Markets"
    }
    df_macro["cluster_name"] = df_macro["cluster"].map(cluster_names)
    df_macro.to_csv("data/clustered_streaming_data.csv", index=False)
    print("Clustering completed. Assigned clusters:")
    print(df_macro[["country", "cluster_name"]])
    return df_macro

def build_influence_network():
    survey_df = pd.read_csv("data/survey_responses.csv")

    from data_processing import clean_country_name
    survey_df["viewer_country"] = survey_df.iloc[:, 1].apply(clean_country_name)
    origin_col = survey_df.columns[7]
    
    G = nx.DiGraph()
    for _, row in survey_df.iterrows():
        viewer = row["viewer_country"]
        origins = str(row[origin_col]).split(";")
        for org in origins:
            org = org.strip()
            if "Japan" in org:
                target = "Japan"
            elif "United States" in org:
                target = "United States"
            elif "South Korea" in org:
                target = "South Korea"
            elif "China" in org:
                target = "China"
            elif "France" in org:
                target = "France"
            else:
                continue
            
            if G.has_edge(target, viewer):
                G[target][viewer]["weight"] += 1
            else:
                G.add_edge(target, viewer, weight=1)
                
    print("\nInfluence Graph Nodes (Content exporters -> Viewers):")
    for u, v, data in G.edges(data=True):
        print(f"{u} ---> {v} (weight: {data['weight']})")
    return G

if __name__ == "__main__":
    run_clustering()
    build_influence_network()