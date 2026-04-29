from backend.agents.agents import (
    retrieval_agent,
    understanding_agent,
    decision_agent,
    report_agent
)

def run_agents(context, query):

    step1 = retrieval_agent(context, query)

    step2 = understanding_agent(step1)

    step3 = decision_agent(step2)

    step4 = report_agent(step3)

    return {
        "report": step4
    }
