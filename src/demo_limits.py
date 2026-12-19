import time
from collections import deque
from threading import Lock
import streamlit as st

MAX_PER_MINUTE = 3
MAX_PER_DAY = 30


@st.cache_resource
def get_usage_tracker():

    return {
        "timestamps": deque(),
        "lock": Lock()
    }


def reserve_question():

    tracker = get_usage_tracker()

    with tracker["lock"]:

        now = time.monotonic()
        timestamps = tracker["timestamps"]

        while timestamps and now - timestamps[0] >= 86400:
            timestamps.popleft()

        if len(timestamps) >= MAX_PER_DAY:
            return "Daily demo limit reached. Please try again later."

        recent = sum(
            now - timestamp < 60
            for timestamp in timestamps
        )

        if recent >= MAX_PER_MINUTE:
            return "Demo is temporarily busy. Please try again shortly."

        timestamps.append(now)

        return None