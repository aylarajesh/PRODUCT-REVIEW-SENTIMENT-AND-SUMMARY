# Block 8: The pipeline
import os
from importlib import import_module

from langchain_core.runnables import RunnableLambda, RunnablePassthrough

from productreviewsentimentandsummary import config  # loads the Langfuse keys
from productreviewsentimentandsummary.analysis import analysis


# Step 1: remove extra spaces and blank lines around the review
def preprocess(x):
    return {"review": x["review"].strip()}


# Write a customer reply based on the result of the review analysis.
def make_reply(result):
    sentiment = str(result.get("sentiment", "neutral")).lower()

    if "positive" in sentiment:
        return "Thank you for your positive feedback! We're glad you enjoyed the product."
    if "negative" in sentiment:
        return "We're sorry your experience was not satisfactory. Please contact us so we can help resolve the issue."
    return "Thank you for sharing your feedback. We appreciate your comments."


branch = RunnableLambda(make_reply)


# Add the reply to the analysis and return a small support ticket.
# Add the reply to the analysis and return the ticket for the UI.
def make_ticket(result):
    return {
        "sentiment": result.get("sentiment", ""),
        "sentiment_score": str(result.get("sentiment_score", "")).strip(),
        "key_points": result.get("topics", []),
        "summary": str(result.get("summary", "")).strip(),
        "reply": result.get("reply", ""),
        "review": result.get("review", ""),
    }

# The whole pipeline. "|" passes the output of one step into the next:
# clean the text -> analyse it -> write a reply -> build the ticket
# assign() keeps the analysis results and adds "reply" to them
pipeline = (
    RunnableLambda(preprocess)
    | analysis
    | RunnablePassthrough.assign(reply=branch)
    | RunnableLambda(make_ticket)
)

# Trace every step in Langfuse. Skipped when there are no Langfuse keys.
tracer = (
    import_module("langfuse.langchain").CallbackHandler()
    if os.environ.get("LANGFUSE_SECRET_KEY")
    else None
)
if tracer:
    pipeline = pipeline.with_config(run_name="review-pipeline", callbacks=[tracer])


# Print a ticket, one field per line (:18 pads the names so they line up)
def show(ticket):
    for key, value in ticket.items():
        print(f"{key:18}: {value}")
