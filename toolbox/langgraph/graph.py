"""LangGraph: fixed steps with a memory, a second try and a person who decides in the middle.

    sort > check > draft > the person > done
           check: not enough text? Reject.   The person wants a change? Draft again, with the comment.

Run the example without any key:  python graph.py
Put it to use: into backend/, and "langgraph" with its version into requirements.txt. Change the state and the steps.
"""
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, RetryPolicy, interrupt

QUEUES = ["order", "return", "other"]
AGAIN = RetryPolicy(max_attempts=3, initial_interval=1)  # a service that fails once gets a second and third try


class State(TypedDict, total=False):
    text: str          # what came in
    queue: str         # sort: one of QUEUES
    draft: str         # draft: the answer, written only from the text
    comment: str       # the person: what to change
    result: str        # done or rejected
    path: list[str]    # every step adds its name, so the way can be read afterwards


def build(ask):
    """`ask(rules, text, fields)` is the one function that talks to the model, for example backend/ai.py."""

    def sort(state):
        answer = ask("Choose the queue for this message.", state["text"], {"queue": QUEUES})
        return {"queue": answer["queue"], "path": ["sort"]}

    def check(state):  # code decides what code can decide
        return {"path": state["path"] + ["check"]}

    def draft(state):
        wish = f"\nChange this: {state['comment']}" if state.get("comment") else ""
        answer = ask("Write a short, polite answer. Use only facts from the message." + wish, state["text"], {"draft": str})
        return {"draft": answer["draft"], "path": state["path"] + ["draft"]}

    def person(state):  # the graph stops here until the person has answered
        answer = interrupt({"draft": state["draft"]})
        return {"comment": "" if answer["ok"] else answer["comment"], "path": state["path"] + ["person"]}

    def done(state):
        return {"result": "done", "path": state["path"] + ["done"]}

    def reject(state):
        return {"result": "rejected", "path": state["path"] + ["reject"]}

    graph = StateGraph(State)
    graph.add_node("sort", sort, retry_policy=AGAIN)
    graph.add_node("check", check)
    graph.add_node("draft", draft, retry_policy=AGAIN)
    for step in (person, done, reject):
        graph.add_node(step.__name__, step)
    graph.add_edge(START, "sort")
    graph.add_edge("sort", "check")
    graph.add_conditional_edges("check", lambda state: "draft" if len(state["text"].split()) >= 3 else "reject", ["draft", "reject"])
    graph.add_edge("draft", "person")
    graph.add_conditional_edges("person", lambda state: "draft" if state["comment"] else "done", ["draft", "done"])
    graph.add_edge("done", END)
    graph.add_edge("reject", END)
    return graph.compile(checkpointer=InMemorySaver())  # online: a saver in the database, this one forgets at a restart


if __name__ == "__main__":
    def example(rules, text, fields):  # plays the model, so that the example needs no key
        return {"queue": "return"} if "queue" in fields else {"draft": "Thank you. " + ("Here is the short version." if "Change this" in rules else "You can send it back.")}

    flow, case = build(example), {"configurable": {"thread_id": "case-1"}}  # one thread per case
    print(flow.get_graph().draw_mermaid())
    print("Waits for the person:", flow.invoke({"text": "The shoes do not fit me"}, case)["__interrupt__"][0].value)
    print("Wants a change:      ", flow.invoke(Command(resume={"ok": False, "comment": "shorter"}), case)["__interrupt__"][0].value)
    print("Says yes:            ", flow.invoke(Command(resume={"ok": True}), case))
