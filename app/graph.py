from typing import TypedDict

from langgraph.graph import END, START, StateGraph

from app.rag_pipeline import generate_answer, retrieve_relevant_chunks


class GraphState(TypedDict):
    question: str
    chunks: list[dict]
    answer: str


def retrieve_node(state: GraphState) -> dict:
    chunks = retrieve_relevant_chunks(state["question"])
    return {"chunks": chunks}


def generate_node(state: GraphState) -> dict:
    answer = generate_answer(state["question"], state["chunks"])
    return {"answer": answer}


def build_graph():
    graph = StateGraph(GraphState)
    graph.add_node("retrieve", retrieve_node)
    graph.add_node("generate", generate_node)

    graph.add_edge(START, "retrieve")
    graph.add_edge("retrieve", "generate")
    graph.add_edge("generate", END)

    return graph.compile()


if __name__ == "__main__":
    app = build_graph()
    result = app.invoke({"question": "What does Krishna say about performing action without attachment?"})

    print("=== ANSWER ===")
    print(result["answer"])
