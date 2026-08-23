from google.adk import Agent, Workflow

generate_fruit_agent = Agent(
    name="generate_sql",
    instruction="Generate sql scritp with correct format for given task",
)

generate_benefit_agent = Agent(
    name="validate_sql",
    instruction="Validate sql if it is correct and meaningful.",
)

root_agent = Workflow(
    name="root_agent",
    edges=[("START", generate_fruit_agent, generate_benefit_agent)],
)