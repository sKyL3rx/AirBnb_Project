import streamlit as st
import pandas as pd
import plotly.express as px


st.set_page_config(
    page_title="NYC Airbnb Dashboard",
    page_icon="🏠",
    layout="wide"
)

# --------------------------------------------------
# Load data
# --------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data/airbnb_cleaned.csv")
    return df


df = load_data()

# --------------------------------------------------
# Dashboard title
# --------------------------------------------------
st.title("🏠 Airbnb Rental Patterns in New York City")

st.write(
    """
    This interactive dashboard explores Airbnb listings in New York City.
    It focuses on how **location**, **room type**, **price**, and **availability**
    vary across neighborhoods and boroughs.

    Use the filters in the sidebar to explore different parts of the market.
    """
)

# --------------------------------------------------
# Sidebar filters
# --------------------------------------------------
st.sidebar.header("Filters")

neighbourhood_groups = sorted(df["neighbourhood_group"].dropna().unique())

selected_groups = st.sidebar.multiselect(
    "Select borough(s):",
    options=neighbourhood_groups,
    default=neighbourhood_groups
)

room_types = sorted(df["room_type"].dropna().unique())

selected_room_types = st.sidebar.multiselect(
    "Select room type(s):",
    options=room_types,
    default=room_types
)

min_price = int(df["price"].min())
max_price = int(df["price"].quantile(0.99))
default_max_price = int(df["price"].quantile(0.95))

price_range = st.sidebar.slider(
    "Select price range:",
    min_value=min_price,
    max_value=max_price,
    value=(min_price, default_max_price)
)

# --------------------------------------------------
# Apply filters
# --------------------------------------------------
filtered_df = df[
    (df["neighbourhood_group"].isin(selected_groups)) &
    (df["room_type"].isin(selected_room_types)) &
    (df["price"] >= price_range[0]) &
    (df["price"] <= price_range[1])
].copy()

if filtered_df.empty:
    st.warning("No listings match the selected filters. Please adjust the filters.")
    st.stop()

# --------------------------------------------------
# Main insights
# --------------------------------------------------
top_borough = filtered_df["neighbourhood_group"].value_counts().idxmax()
top_room_type = filtered_df["room_type"].value_counts().idxmax()
median_price = filtered_df["price"].median()
avg_availability = filtered_df["availability_365"].mean()

st.markdown(
    f"""
    ### Main takeaway

    In the current selection, **{top_borough}** has the most Airbnb listings,
    **{top_room_type}** is the most common room type, and the median nightly
    price is **${median_price:.0f}**.
    """
)

st.divider()

# --------------------------------------------------
# Tabs
# --------------------------------------------------
tab_overview, tab_map, tab_neighborhood_price, tab_room_type_price, tab_availability, tab_data = st.tabs(
    [
        "Overview",
        "Viz 1: Map",
        "Viz 2: Neighborhood Price",
        "Viz 3: Room Type Price",
        "Viz 4: Availability",
        "Data"
    ]
)

# --------------------------------------------------
# Overview tab
# --------------------------------------------------
with tab_overview:
    st.subheader("Dashboard Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Listings", f"{len(filtered_df):,}")
    col2.metric("Median Price", f"${filtered_df['price'].median():.0f}")
    col3.metric("Average Availability", f"{filtered_df['availability_365'].mean():.0f} days")
    col4.metric("Average Reviews", f"{filtered_df['number_of_reviews'].mean():.1f}")

    st.write(
        f"""
        The filtered dataset includes **{len(filtered_df):,} listings**.
        Most listings are located in **{top_borough}**, and the most common room type is
        **{top_room_type}**.

        This dashboard includes four visualizations:

        1. **Map**: where Airbnb listings are located.
        2. **Neighborhood Price**: which neighborhoods have the highest median prices.
        3. **Room Type Price**: how price varies by room type.
        4. **Availability**: how available listings are throughout the year.
        """
    )

# --------------------------------------------------
# Visualization 1: Map
# --------------------------------------------------
with tab_map:
    st.subheader("Visualization 1: Where are Airbnb listings located?")

    map_df = filtered_df.sample(
        min(len(filtered_df), 7000),
        random_state=42
    )

    fig_map = px.scatter_mapbox(
        map_df,
        lat="latitude",
        lon="longitude",
        color="room_type",
        hover_name="name",
        hover_data={
    "neighbourhood": True,
    "neighbourhood_group": True,
    "price": ":$,.0f",
    "room_type": True,
    "availability_365": True,
    "latitude": False,
    "longitude": False
},
        center={"lat": 40.7128, "lon": -74.0060},
        zoom=10,
        height=700,
        title="",
        labels={
            "room_type": "Room Type"
        }
    )

    fig_map.update_traces(
        marker=dict(size=8, opacity=0.75)
    )

    fig_map.update_layout(
    title_text="",
    mapbox_style="carto-positron",
    margin={"r": 0, "t": 10, "l": 0, "b": 0},
    hoverlabel=dict(font_size=14),

    legend=dict(
        title=dict(
            text="Room Type",
            font=dict(size=20)
        ),
        font=dict(size=18),
        itemsizing="constant",
        bgcolor="rgba(255, 255, 255, 0.9)",
        bordercolor="rgba(0, 0, 0, 0.2)",
        borderwidth=1,
        x=1.02,
        y=1
    )
)

    st.plotly_chart(
        fig_map,
        use_container_width=True,
        config={
            "scrollZoom": True,
            "displayModeBar": True
        }
    )

    st.info(
        f"Insights: Most listings "
        f"are located in **{top_borough}**, and the most common room type is "
        f"**{top_room_type}**."
    )

# --------------------------------------------------
# Visualization 2: Median price by neighborhood
# --------------------------------------------------
with tab_neighborhood_price:
    st.subheader("Visualization 2: Which neighborhoods have the highest median prices?")

    neighbourhood_summary = (
    filtered_df
    .groupby(["neighbourhood_group", "neighbourhood"])
    .agg(
        median_price=("price", "median"),
        listing_count=("id", "count")
    )
    .reset_index()
)

    neighbourhood_summary = neighbourhood_summary[
        neighbourhood_summary["listing_count"] >= 20
    ]

    if neighbourhood_summary.empty:
        st.info(
            "Not enough listings to compare neighborhoods. "
            "Try selecting more boroughs, room types, or a wider price range."
        )
    else:
        top_neighbourhoods = (
            neighbourhood_summary
            .sort_values("median_price", ascending=False)
            .head(15)
            .copy()
        )

        top_neighbourhoods["is_highest"] = (
            top_neighbourhoods["median_price"] == top_neighbourhoods["median_price"].max()
        )

        fig_bar = px.bar(
            top_neighbourhoods,
            x="median_price",
            y="neighbourhood",
            orientation="h",
            text="median_price",
            color="is_highest",
            color_discrete_map={
                True: "#1f77b4",
                False: "#d9d9d9"
            },
            title="",
            labels={
                "median_price": "Median Price ($)",
                "neighbourhood": "Neighborhood"
            }
        )

        fig_bar.update_traces(
            texttemplate="$%{text:.0f}",
            textposition="outside"
        )

        fig_bar.update_layout(
            title_text="",
            showlegend=False,
            yaxis={"categoryorder": "total ascending"},
            xaxis_title="Median Price ($)",
            yaxis_title="Neighborhood",
            margin={"r": 90, "t": 20, "l": 20, "b": 40}
        )

        st.plotly_chart(fig_bar, use_container_width=True)

        highest_neighborhood = top_neighbourhoods.iloc[0]

        st.info(
            f"Insights: **{highest_neighborhood['neighbourhood']}** has the highest "
            f"median price among neighborhoods with at least 20 listings. "
        )

# --------------------------------------------------
# Visualization 3: Price by room type
# --------------------------------------------------
with tab_room_type_price:
    st.subheader("Visualization 3: How does price vary by room type?")

    room_price_summary = (
        filtered_df
        .groupby("room_type")["price"]
        .median()
        .sort_values(ascending=False)
    )

    highest_room_type = room_price_summary.index[0]
    highest_room_price = room_price_summary.iloc[0]

    price_cap = filtered_df["price"].quantile(0.95)
    box_df = filtered_df[filtered_df["price"] <= price_cap].copy()

    fig_box = px.box(
        box_df,
        x="room_type",
        y="price",
        color="room_type",
        points=False,
        title="",
        labels={
            "room_type": "Room Type",
            "price": "Price ($)"
        }
    )

    fig_box.update_layout(
        title_text="",
        showlegend=False,
        xaxis_title="Room Type",
        yaxis_title="Price ($)",
        margin={"r": 40, "t": 20, "l": 40, "b": 40}
    )

    st.plotly_chart(fig_box, use_container_width=True)

    st.info(
        f"Insights: "
        f"**{highest_room_type}** has the highest median price at approximately "
        f"**${highest_room_price:.0f}** per night."
    )

# --------------------------------------------------
# Visualization 4: Availability
# --------------------------------------------------
with tab_availability:
    st.subheader("Visualization 4: How available are listings throughout the year?")

    availability_df = filtered_df.copy()

    # Group availability
    availability_labels = [
        "0 days",
        "1–90 days",
        "91–180 days",
        "181–270 days",
        "271–365 days"
    ]

    availability_df["availability_group"] = pd.cut(
        availability_df["availability_365"],
        bins=[-1, 0, 90, 180, 270, 365],
        labels=availability_labels
    )

    availability_summary = (
        availability_df
        .groupby("availability_group", observed=False)
        .size()
        .reset_index(name="listing_count")
    )

    availability_summary["percent"] = (
        availability_summary["listing_count"] /
        availability_summary["listing_count"].sum() * 100
    )

    most_common_row = availability_summary.loc[
        availability_summary["percent"].idxmax()
    ]

    most_common_group = str(most_common_row["availability_group"])
    most_common_percent = most_common_row["percent"]

    availability_summary["focus"] = availability_summary["availability_group"].astype(str).apply(
        lambda x: "Most common range" if x == most_common_group else "Other ranges"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Most Common Range", most_common_group)
    col2.metric("Listings in This Range", f"{most_common_percent:.1f}%")
    col3.metric("Average Availability", f"{avg_availability:.0f} days")

    fig_availability = px.bar(
        availability_summary,
        x="availability_group",
        y="percent",
        color="focus",
        text="percent",
        title="",
        color_discrete_map={
            "Most common range": "#EF553B",
            "Other ranges": "#D9D9D9"
        },
        labels={
            "availability_group": "Available Days per Year",
            "percent": "Percent of Listings"
        }
    )

    fig_availability.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside",
        marker_line_width=0
    )

    fig_availability.update_layout(
        title_text="",
        showlegend=False,
        xaxis_title="Available Days per Year",
        yaxis_title="Percent of Listings",
        bargap=0.35,
        margin={"r": 40, "t": 40, "l": 40, "b": 40},
        plot_bgcolor="white",
        paper_bgcolor="white"
    )

    fig_availability.update_xaxes(
        categoryorder="array",
        categoryarray=availability_labels
    )

    fig_availability.update_yaxes(
        ticksuffix="%",
        gridcolor="rgba(0,0,0,0.08)",
        range=[0, min(100, availability_summary["percent"].max() + 15)]
    )


    st.plotly_chart(fig_availability, use_container_width=True)

    st.info(
    f"**Insights:** The bar shows the most "
    f"common range: **{most_common_group}**, which represents **{most_common_percent:.1f}%** "
    f"of listings in the filtered data."
)
# --------------------------------------------------
# Data tab
# --------------------------------------------------
with tab_data:
    st.subheader("Filtered Data Preview")

    st.write(
        """
        This table shows the first 100 rows after applying the selected filters.
        It is included for transparency and allows users to inspect the underlying data.
        """
    )

    csv = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download filtered data as CSV",
        data=csv,
        file_name="airbnb_cleaned.csv",
        mime="text/csv"
    )

    st.dataframe(filtered_df.head(100), use_container_width=True)

# --------------------------------------------------
# Overall conclusion
# --------------------------------------------------
st.divider()

st.subheader("Overall conclusion")

st.write(
    f"""
    Based on the selected filters, Airbnb listings are most concentrated in
    **{top_borough}**, while **{top_room_type}** is the most common room type.

    Price patterns vary strongly by neighborhood and room type, and availability
    helps show how active listings may be throughout the year.

    Overall, **location** and **room type** appear to be two of the strongest factors
    shaping Airbnb rental patterns in New York City.
    """
)