# pipeline connects all the agents


from src.agents.agents import build_search_agent, build_scrape_agent, writer_chain, critic_chain



def run_research_pipeline(topic: str) -> dict:
    state = {}


    #Step1 search agent
    print("search agent working")

    search_agent = build_search_agent()
    search_results = search_agent.invoke({
        "messages": [("user", f"find recent, reliable and detailed information about: {topic}")]
    })
    state["search_results"] = search_results["messages"][-1].content

    print(f"\nSearch results:\n{state['search_results']}")


    #Step2 reader agent
    print("reader agent working")

    reader_agent = build_scrape_agent()
    reader_results = reader_agent.invoke({
        "messages": [
            (
                "user",
                "Scrape the URLs in these search results and extract relevant "
                f"information:\n{state['search_results']}",
            )
        ]
    })

    state["scraped_results"] = reader_results["messages"][-1].content

    #step3 writer chain
    print("writer chain working")

    research_combined = (
        f"Research gathered from search agent: {state['search_results']}\n\n"
        f"Research gathered from reader agent: {state['scraped_results']}"
    )

    state["report"] = writer_chain.invoke({
        "topic": topic,
        "research": research_combined
    })


    #step4 critic chain

    print("critic chain working")

    state["critic_feedback"] = critic_chain.invoke({
        "report": state["report"]
    })

    return state
