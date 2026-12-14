import html
import re
import time
from pathlib import Path

import streamlit as st

from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain


def invoke_with_retry(runnable, payload, tries=5):
    """Wait and retry when Groq says the per-minute token limit is reached."""
    for attempt in range(tries):
        try:
            return runnable.invoke(payload)
        except Exception as error:
            found = re.search(r"try again in (?:(\d+)m)?([\d.]+)s", str(error))
            if "rate_limit" not in str(error) or not found or attempt == tries - 1:
                raise
            wait = int(found.group(1) or 0) * 60 + float(found.group(2)) + 2
            if wait > 90:
                raise
            st.toast(f"Groq limit reached. Retrying in {wait:.0f} seconds.")
            time.sleep(wait)


def run_with_progress(topic, on_step):
    """Same steps as pipeline.py, with progress updates for the UI."""
    state = {}

    on_step("search_results", "running")
    result = invoke_with_retry(build_search_agent(), {
        "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
    })
    state["search_results"] = result["messages"][-1].content
    on_step("search_results", "done")

    on_step("scraped_content", "running")
    result = invoke_with_retry(build_reader_agent(), {
        "messages": [("user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_results'][:800]}"
        )]
    })
    state["scraped_content"] = result["messages"][-1].content
    on_step("scraped_content", "done")

    on_step("report", "running")
    research = (
        f"SEARCH RESULTS : \n {state['search_results']} \n\n"
        f"DETAILED SCRAPED CONTENT : \n {state['scraped_content']}"
    )
    state["report"] = invoke_with_retry(writer_chain, {"topic": topic, "research": research})
    on_step("report", "done")

    on_step("feedback", "running")
    state["feedback"] = invoke_with_retry(critic_chain, {"report": state["report"]})
    on_step("feedback", "done")
    return state

# key, name, task, colour
STAGES = [
    ("search_results", "Search", "Hunting for recent sources", "#3DD6F5"),
    ("scraped_content", "Reader", "Reading the best page", "#B89CFF"),
    ("report", "Writer", "Drafting your report", "#FF9F1C"),
    ("feedback", "Critic", "Challenging the draft", "#4ADE80"),
]
EXAMPLES = ["Solid-state batteries", "Urban heat islands in Delhi",
            "Explainable AI in healthcare"]
LABELS = {"waiting": "Waiting", "running": "Working", "done": "Done", "failed": "Failed"}

CSS_FILE = Path(__file__).parent / "style.css"


def as_text(value) -> str:
    """Accept a plain string, a LangChain message, or a list of content blocks."""
    value = getattr(value, "content", value)
    if isinstance(value, list):
        return "\n".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in value)
    return str(value)


def show_markdown(value):
    st.markdown(as_text(value).replace("$", "\\$"))


def draw_relay(slot, statuses):
    nodes = ""
    for number, (key, name, task, colour) in enumerate(STAGES, 1):
        status = statuses[key]
        mark = "✓" if status == "done" else str(number)
        nodes += (f'<div class="node {status}" style="--c:{colour}"><div class="orb">{mark}</div>'
                  f'<div class="name">{name}</div><div class="task">{task}</div>'
                  f'<div class="state">{LABELS[status]}</div></div>')
    slot.markdown(f'<div class="relay">{nodes}</div>', unsafe_allow_html=True)


def use_example():
    if st.session_state.example:
        st.session_state.topic = st.session_state.example


def open_past(item):
    st.session_state.result = item


st.set_page_config(page_title="Research Desk", page_icon="🔎", layout="wide")
st.markdown(f"<style>{CSS_FILE.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True)
history = st.session_state.setdefault("history", [])

st.markdown(
    f'<div class="hero"><h1>Research any topic</h1>'
    f'<p>{html.escape("Four agents search, read, write and critique your topic.")}</p></div>',
    unsafe_allow_html=True,
)

with st.container(key="search"):
    with st.form("research", border=False):
        topic = st.text_input("Research topic", key="topic", label_visibility="collapsed",
                              placeholder="Type a research topic")
        start = st.form_submit_button("Start research", type="primary", width="stretch")
    st.pills("Try an example", EXAMPLES, key="example", on_change=use_example)

slot = st.empty()
done_before = "result" in st.session_state and not start
statuses = {s[0]: "done" if done_before else "waiting" for s in STAGES}
draw_relay(slot, statuses)


def on_step(key, status):
    statuses[key] = status
    draw_relay(slot, statuses)


if start:
    if not topic.strip():
        st.warning("Enter a topic to start the research.")
    else:
        st.session_state.pop("result", None)
        began = time.time()
        try:
            state = run_with_progress(topic.strip(), on_step)
            item = {"topic": topic.strip(), "seconds": round(time.time() - began), **state}
            st.session_state.result = item
            history.insert(0, item)
        except Exception as error:
            for key, status in statuses.items():
                if status == "running":
                    on_step(key, "failed")
            st.error("The research stopped. Check your API keys and internet "
                     "connection, then start again.")
            st.exception(error)

with st.sidebar:
    st.header("Past research")
    if not history:
        st.caption("Finished reports from this session appear here.")
    for index, item in enumerate(history):
        st.button(item["topic"], key=f"past{index}", width="stretch",
                  on_click=open_past, args=(item,))

result = st.session_state.get("result")
if result:
    report = as_text(result["report"])
    urls = set(re.findall(r"https?://[^\s)\]>\"']+", as_text(result["search_results"])))
    score = re.search(r"score\D{0,10}?(\d+(?:\.\d+)?)\s*/\s*10",
                      as_text(result["feedback"]), re.IGNORECASE)

    st.header(result["topic"])
    stats = [("Time taken", f"{result['seconds']} s"), ("Words", len(report.split()))]
    if urls:
        stats.append(("Links found", len(urls)))
    if score:
        stats.append(("Critic's score", f"{score.group(1)}/10"))
    for column, (label, value) in zip(st.columns(len(stats)), stats):
        column.metric(label, value, border=True)

    tabs = st.tabs(["Report", "Critic's review", "Scraped page", "Search results"])
    with tabs[0]:
        st.download_button("Download report", report, file_name="research_report.md",
                           icon=":material/download:", on_click="ignore")
        with st.container(key="paper"):
            show_markdown(report)
    for tab, key in zip(tabs[1:], ["feedback", "scraped_content", "search_results"]):
        with tab:
            with st.container(border=True):
                show_markdown(result[key])