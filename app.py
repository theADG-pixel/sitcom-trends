import pandas as pd
from pytrends.request import TrendReq
import plotly.graph_objects as go
import streamlit as st
import time

st.title("Sitcom Popularity Tracker")
st.write("Analyzing Google Trends data for 10 popular sitcoms from 2004-2024")

@st.cache_data
def load_data():
    pytrends = TrendReq(hl='en-US', tz=360)
    sitcoms = [
        "Friends", "The Office", "Seinfeld",
        "The Big Bang Theory", "How I Met Your Mother",
        "Modern Family", "Brooklyn Nine-Nine",
        "Parks and Recreation", "New Girl", "Schitt's Creek"
    ]
    all_data = {}
    for sitcom in sitcoms:
        pytrends.build_payload([sitcom], timeframe='2004-01-01 2024-01-01')
        data = pytrends.interest_over_time()
        if not data.empty:
            all_data[sitcom] = data[sitcom]
        time.sleep(2)
    df = pd.DataFrame(all_data)
    df.index = pd.to_datetime(df.index)
    premiere_dates = {
        "Friends": "1994-09-01",
        "The Office": "2005-03-01",
        "Seinfeld": "1989-07-01",
        "The Big Bang Theory": "2007-09-01",
        "How I Met Your Mother": "2005-09-01",
        "Modern Family": "2009-09-01",
        "Brooklyn Nine-Nine": "2013-09-01",
        "Parks and Recreation": "2009-04-01",
        "New Girl": "2011-09-01",
        "Schitt's Creek": "2015-01-01"
    }
    for sitcom, date in premiere_dates.items():
        if sitcom in df.columns:
            df.loc[df.index < date, sitcom] = 0
    return df

df = load_data()

st.header("Popularity Over Time")
selected = st.multiselect(
    "Select sitcoms to compare:",
    options=df.columns.tolist(),
    default=["Friends", "The Office"]
)

key_events = {
    "Friends on Netflix": "2015-01-01",
    "The Office on Netflix": "2021-01-01",
    "HIMYM Finale": "2014-03-01",
    "BBT Finale": "2019-05-01",
    "Schitt's Creek on Netflix": "2017-01-01",
    "B99 Cancelled/Revived": "2018-05-01",
}

show_events = st.checkbox("Show key events", value=True)

if selected:
    fig = go.Figure()
    for sitcom in selected:
        fig.add_trace(go.Scatter(
            x=df.index,
            y=df[sitcom],
            name=sitcom,
            mode='lines'
        ))
    if show_events:
        for event, date in key_events.items():
            fig.add_vline(
                x=date,
                line_dash="dash",
                line_color="gray",
                annotation_text=event,
                annotation_textangle=-90,
                annotation_font_size=10
            )
    fig.update_layout(
        xaxis_title='Year',
        yaxis_title='Search Interest (0-100)',
        hovermode='x unified',
        height=600
    )
    st.plotly_chart(fig, use_container_width=True)

st.header("IMDb Rating vs Average Search Interest")
imdb_ratings = {
    "Friends": 8.5, "The Office": 8.9, "Seinfeld": 8.8,
    "The Big Bang Theory": 8.1, "How I Met Your Mother": 8.3,
    "Modern Family": 8.4, "Brooklyn Nine-Nine": 8.4,
    "Parks and Recreation": 8.6, "New Girl": 7.7, "Schitt's Creek": 8.5
}
ratings_df = pd.DataFrame({
    'Sitcom': list(imdb_ratings.keys()),
    'IMDb Rating': list(imdb_ratings.values()),
    'Avg Interest': [df[s].mean().round(2) for s in imdb_ratings.keys()]
})
fig2 = go.Figure()
fig2.add_trace(go.Bar(
    x=ratings_df['Sitcom'],
    y=ratings_df['IMDb Rating'],
    name='IMDb Rating',
    marker_color='steelblue',
    yaxis='y'
))
fig2.add_trace(go.Scatter(
    x=ratings_df['Sitcom'],
    y=ratings_df['Avg Interest'],
    name='Avg Search Interest',
    mode='lines+markers',
    marker_color='tomato',
    yaxis='y2'
))
fig2.update_layout(
    yaxis=dict(title='IMDb Rating', range=[7, 9.5]),
    yaxis2=dict(title='Avg Search Interest', overlaying='y', side='right'),
    hovermode='x unified',
    height=500
)
st.plotly_chart(fig2, use_container_width=True)

st.header("Best Sitcom Afterlife")
end_dates = {
    "Friends": "2004-05-01", "The Office": "2013-05-01",
    "Seinfeld": "1998-05-01", "The Big Bang Theory": "2019-05-01",
    "How I Met Your Mother": "2014-03-01", "Modern Family": "2020-04-01",
    "Brooklyn Nine-Nine": "2021-09-01", "Parks and Recreation": "2015-02-01",
    "New Girl": "2018-05-01", "Schitt's Creek": "2020-04-01"
}
afterlife = {}
for sitcom, end_date in end_dates.items():
    after = df.loc[df.index > end_date, sitcom]
    if len(after) > 0:
        afterlife[sitcom] = after.mean().round(2)
afterlife_df = pd.DataFrame({
    'Sitcom': list(afterlife.keys()),
    'Avg Interest After Ending': list(afterlife.values())
}).sort_values('Avg Interest After Ending', ascending=True)
fig3 = go.Figure(go.Bar(
    x=afterlife_df['Avg Interest After Ending'],
    y=afterlife_df['Sitcom'],
    orientation='h',
    marker_color='mediumseagreen'
))
fig3.update_layout(
    xaxis_title='Avg Search Interest After Show Ended',
    height=500
)
st.plotly_chart(fig3, use_container_width=True)