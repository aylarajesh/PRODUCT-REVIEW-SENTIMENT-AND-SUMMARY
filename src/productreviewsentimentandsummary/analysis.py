# Block 4: Analysis chains, run in parallel
from langchain_core.output_parsers import CommaSeparatedListOutputParser, StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel, RunnablePassthrough

from productreviewsentimentandsummary.guard import guard_chain
from productreviewsentimentandsummary.llm import llm
from productreviewsentimentandsummary.prompts import get_prompt


# A chain: fill in the prompt -> ask the model -> take the answer as plain text
def make_chain(name):
    return get_prompt(name) | llm | StrOutputParser()


# Topics / Key points parser
list_parser = CommaSeparatedListOutputParser()
topics_prompt = get_prompt("topics").partial(
    format_instructions=list_parser.get_format_instructions()
)

# Inline prompts for score and one-sentence summary (no Langfuse upload required)
score_prompt = ChatPromptTemplate.from_template(
    "Rate the sentiment of this product review from 0.0 (very negative) to 1.0 (very positive). "
    "Return ONLY the numeric score (for example: 0.85).\n\nReview: {review}"
)

summary_prompt = ChatPromptTemplate.from_template(
    "Write a single concise one-sentence executive summary strictly from this product review.\n\n"
    "Review: {review}"
)

# Run all checks in parallel
analysis = RunnableParallel(
    sentiment=make_chain("sentiment"),
    sentiment_score=score_prompt | llm | StrOutputParser(),
    topics=topics_prompt | llm | list_parser,
    summary=summary_prompt | llm | StrOutputParser(),
    severity=make_chain("severity"),
    spam=make_chain("spam"),
    guard=guard_chain,
    review=RunnablePassthrough().pick("review"),
)