# Prompts: managed in Langfuse when LANGFUSE_SECRET_KEY is set, with local backups
# Langfuse writes variables as {{name}}. LangChain writes them as {name}.
import os

from langchain_core.prompts import ChatPromptTemplate
from langfuse import get_client

from productreviewsentimentandsummary import config  # loads .env keys

# True when a Langfuse secret key is set in the environment
use_langfuse = bool(os.environ.get("LANGFUSE_SECRET_KEY"))

# Local backup texts (also uploaded to Langfuse via upload_prompts())
PROMPTS = {
    "sentiment": """You are a strict sentiment classifier.
Classify the customer review as one of: positive, negative, neutral, mixed.
Respond with only the label""",

    "severity": """You detect severity in customer reviews.
Possible labels: low, medium, high, critical.
Treat damage, refund threats, legal mentions and social media threats as very important.
Respond with only the label.""",

    "spam": """You detect spam or fake reviews.
If the review looks real, respond not_spam.
If it is spam, bot-like, promotional or irrelevant, respond spam.
Respond with only the label.""",

    "topics": """You extract topics from e-commerce reviews.
Allowed topics: product_quality, delivery, customer_service, pricing, features, other.
{{format_instructions}}""",

    "sentiment_score": """You are a sentiment score generator.
Analyze the review and output a single floating-point number between 0.0 (extremely negative) and 1.0 (extremely positive).
Respond with only the number.""",

    "key_points": """You are a precise information extractor.
Extract the key points from the customer review as a comma-separated list.
Strictly use only facts mentioned in the review. Keep the points short and clear.
{{format_instructions}}""",

    "summary": """You are an objective summarizer.
Summarize the customer review in one simple sentence based strictly on the content provided.
Do not add any external interpretations.""",
}


# Build a chat prompt in Langfuse format: instructions first, then the review
def make_messages(name: str) -> list[dict]:
    return [
        {"role": "system", "content": PROMPTS[name]},
        {"role": "user", "content": "Review: {{review}}"},
    ]


# Return the prompt called "name", ready to use in a LangChain chain
def get_prompt(name: str) -> ChatPromptTemplate:
    if not use_langfuse:
        # No Langfuse keys: use the local text. LangChain needs single brackets.
        system_text = PROMPTS[name].replace("{{", "{").replace("}}", "}")
        return ChatPromptTemplate.from_messages(
            [("system", system_text), ("user", "Review: {review}")]
        )

    # If Langfuse cannot be reached, the fallback text is used
    langfuse_prompt = get_client().get_prompt(
        "productreviewsentimentandsummary-" + name,
        type="chat",
        fallback=make_messages(name),
    )
    template = ChatPromptTemplate.from_messages(langfuse_prompt.get_langchain_prompt())
    # Links each trace to the prompt version that was used
    template.metadata = {"langfuse_prompt": langfuse_prompt}
    return template


def upload_prompts() -> None:
    # Run this only once. Every run creates a new version of each prompt.
    langfuse = get_client()
    for name in PROMPTS:
        langfuse.create_prompt(
            name="productreviewsentimentandsummary-" + name,
            type="chat",
            prompt=make_messages(name),
            labels=["production"],
        )
    print("Uploaded", len(PROMPTS), "prompts to Langfuse")