import streamlit as st

from ui.my_calendar import my_calendar
from ui.add_events import add_events
from ui.todos import todo_list


st.set_page_config(page_title="My Calendar", page_icon="📅", layout="wide")

st.title("My Calendar")

todo_list()

st.divider()

my_calendar()

add_event = st.toggle(
    label="Add event?",
    value=False,
    key="add_event"
)

if add_event:
    add_events()