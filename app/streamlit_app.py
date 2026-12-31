# ==== Part 1 · Imports, page settings and colours ====
"""Which Indian species are most at risk, and why?"""

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import URL, create_engine

st.set_page_config(page_title="India's threatened species", layout="wide")

# The IUCN Red List's own colours for its categories. Readers of Red List reports know them.
CATEGORY_COLOURS = {
    "Critically Endangered": "#d81e05",
    "Endangered": "#fc7f3f",
    "Vulnerable": "#f9e814",
    "Near Threatened": "#cce226",
    "Least Concern": "#60c659",
    "Data Deficient": "#d1d1c6",
}
AT_RISK = ["Critically Endangered", "Endangered", "Vulnerable", "Near Threatened"]
INK, GRID, THREAT = "#e6eaf2", "#1f2839", "#d0644a"
PLOT_CONFIG = {"displayModeBar": False}


# ==== Part 2 · Database connection, cache and one chart style ====
@st.cache_resource
def get_engine():
    url = URL.create(
        "postgresql+psycopg",
        username=st.secrets["PGUSER"],
        password=st.secrets["PGPASSWORD"],
        host=st.secrets["PGHOST"],
        database=st.secrets["PGDATABASE"],
        query={"sslmode": st.secrets.get("PGSSLMODE", "require")},
    )
    return create_engine(url, pool_pre_ping=True)


@st.cache_data(ttl=3600)  # re-read the database at most once an hour
def load(sql):
    return pd.read_sql(sql, get_engine())


def style(fig, height, legend=False):
    """Same look for every chart: no title, thin grey grid, IBM Plex Sans font."""
    fig.update_layout(
        height=height,
        margin={"l": 8, "r": 8, "t": 34 if legend else 8, "b": 8},
        font={"family": "IBM Plex Sans, sans-serif", "size": 14, "color": INK},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=legend,
        legend={
            "orientation": "h",
            "x": 0,
            "y": 1.1,
            "title": None,
            "traceorder": "normal",
        },
    )
    fig.update_xaxes(gridcolor=GRID, linecolor=GRID, title=None)
    fig.update_yaxes(gridcolor=GRID, title=None)
    return fig


# ==== Part 3 · Load the data, write the header and the answer ====
version = load("select * from marts.data_version").iloc[0]
species = load("select * from marts.dim_species")
summary = load("select * from marts.fct_threat_summary")
counts = load("select * from marts.fct_category_counts order by risk_rank desc")

assessed = int(counts["n_species"].sum())
threatened = species[species["is_threatened"]]
overall = summary[summary["group_name"] == "All groups"].sort_values("n_species")

st.caption(
    f"IUCN Red List version {version['red_list_version']} · "
    f"{assessed:,} assessed species that live in India"
)
st.title("Which Indian species are most at risk, and why?")
if len(overall):
    top = overall.iloc[-1]
    st.markdown(
        f"#### {len(threatened):,} of the {assessed:,} assessed species are threatened. "
        f"The most common threat to them is **{top['threat'].lower()}**: it affects "
        f"{top['pct_of_group']:.0f}% of threatened species today. "
        f"{int(threatened['is_endemic_india'].sum()):,} of the threatened species live only in India."
    )


# ==== Part 4 · Chart 1 (one bar split by Red List category) ====
st.subheader("How the assessed species are rated")
shown = counts[
    (counts["n_species"] > 0) & counts["category_name"].isin(CATEGORY_COLOURS)
].copy()
shown["category_name"] = pd.Categorical(
    shown["category_name"], categories=list(CATEGORY_COLOURS)
)
shown = shown.sort_values("category_name")
fig = px.bar(
    shown,
    x="pct_of_all",
    y=["All species"] * len(shown),
    color="category_name",
    orientation="h",
    color_discrete_map=CATEGORY_COLOURS,
    custom_data=["n_species"],
    text=[
        f"<b>{code}</b> {n:,}<br>{p:.0f}%"
        for code, n, p in zip(
            shown["category"], shown["n_species"], shown["pct_of_all"]
        )
    ],
)
fig.update_traces(
    marker_line={"color": "#0d1321", "width": 2},
    textposition="inside",
    insidetextanchor="middle",
    textangle=0,
    textfont={"color": "#0d1321", "size": 13},
    hovertemplate="%{fullData.name}: %{customdata[0]:,} species (%{x:.1f}%)<extra></extra>",
)
style(fig, 150, legend=True)
fig.update_layout(
    barmode="stack",
    uniformtext={"minsize": 11, "mode": "hide"},
    legend={"y": 1.02, "yanchor": "bottom"},
    margin={"t": 40},
)
fig.update_xaxes(visible=False, range=[0, 100])
fig.update_yaxes(visible=False)
st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)
st.caption(
    "Threatened = Critically Endangered, Endangered or Vulnerable. "
    "Codes: CR, EN, VU, NT, LC, DD as in the legend. Hover over a slice for its exact count."
)

# ==== Part 5 · Chart 2 (threats) and chart 3 (groups) ====
left, right = st.columns([3, 2], gap="large")
with left:
    st.subheader("Why: the threats they face now")
    fig = px.bar(
        overall,
        x="pct_of_group",
        y="threat",
        orientation="h",
        text="pct_of_group",
        custom_data=["n_species"],
    )
    fig.update_traces(
        marker_color=THREAT,
        texttemplate="%{x:.0f}%",
        textposition="outside",
        cliponaxis=False,
        hovertemplate="%{y}: %{customdata[0]} species (%{x:.1f}%)<extra></extra>",
    )
    style(fig, 34 * len(overall) + 40)
    fig.update_layout(
        margin={"l": 7 * overall["threat"].str.len().max() if len(overall) else 8}
    )
    fig.update_xaxes(
        showgrid=False,
        showticklabels=False,
        range=[0, overall["pct_of_group"].max() * 1.15 if len(overall) else 1],
    )
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)
    st.caption(
        "Share of threatened species facing each threat now. One species can face several "
        "threats, so the bars add up to more than 100%."
    )

with right:
    st.subheader("Which groups are most at risk")
    by_group = (
        species[species["category_name"].isin(AT_RISK)]
        .groupby(["group_name", "category_name"], as_index=False)
        .size()
    )
    order = (
        by_group[by_group["category_name"] != "Near Threatened"]
        .groupby("group_name")["size"]
        .sum()
        .sort_values()
        .index.tolist()[-10:]
    )  # top 10 groups
    by_group = by_group[by_group["group_name"].isin(order)]
    fig = px.bar(
        by_group,
        x="size",
        y="group_name",
        color="category_name",
        orientation="h",
        color_discrete_map=CATEGORY_COLOURS,
        category_orders={"category_name": AT_RISK, "group_name": order[::-1]},
    )
    fig.update_traces(
        marker_line={"color": "#0d1321", "width": 1.5},
        hovertemplate="%{y} · %{fullData.name}: %{x} species<extra></extra>",
    )
    style(fig, 34 * len(order) + 110, legend=True)
    fig.update_layout(
        barmode="stack",
        margin={"t": 44},
        legend={
            "yref": "container",
            "y": 1,
            "yanchor": "top",
            "x": 0,
            "xanchor": "left",
        },
    )
    fig.update_xaxes(
        title="Species at risk (10 groups with the most threatened species)"
    )
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)

# ==== Part 6 · Chart 4 (threats by group heatmap) ====
st.subheader("Threats by species group")
st.caption(
    "Each cell: % of the group's threatened species facing that threat now. Brighter = more. Numbers show from 20% up; hover a cell for its exact value."
)
grid = summary[summary["group_name"] != "All groups"].pivot_table(
    index="group_name", columns="threat", values="pct_of_group", fill_value=0
)
if not grid.empty:
    grid = grid[
        overall.sort_values("n_species", ascending=False)["threat"].tolist()
    ]  # same order as the bars
    fig = px.imshow(
        grid,
        aspect="auto",
        color_continuous_scale=["#151d2e", "#3a2a33", "#6e3a35", "#a24e3d", THREAT],
    )
    labels = grid.map(
        lambda v: f"{v:.0f}" if v >= 20 else ""
    ).values  # numbers only from 20% up
    fig.update_traces(
        xgap=2,
        ygap=2,
        text=labels,
        texttemplate="%{text}",
        hovertemplate="%{y} · %{x}: %{z:.0f}%<extra></extra>",
    )
    style(fig, 40 * len(grid) + 120)
    fig.update_layout(coloraxis_showscale=False)
    fig.update_xaxes(
        side="top",
        tickangle=0,
        showgrid=False,  # break long names over two lines
        ticktext=[
            t.replace(" and ", "<br>and ", 1)
            if " and " in t
            else t.replace(" ", "<br>", 1)
            for t in grid.columns
        ],
        tickvals=list(grid.columns),
        tickfont={"size": 12},
    )
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(fig, width="stretch", config=PLOT_CONFIG)

# ==== Part 7 · Sources ====
st.divider()
st.caption(
    f"Data: IUCN 2026. The IUCN Red List of Threatened Species. Version "
    f"{version['red_list_version']}. https://www.iucnredlist.org. "
    f"Loaded {pd.Timestamp(version['loaded_at']):%d %b %Y}. "
    "Non-commercial portfolio project. This page shows summaries only; "
    "the underlying Red List data is not offered for download."
)
