# Block 2: Model, with a fallback model
from langchain.chat_models import init_chat_model
from langchain.rate_limiters import InMemoryRateLimiter

from productreviewsentimentandsummary import cache  # turns on the Redis cache
from productreviewsentimentandsummary import config

# RATE LIMITER for Gemini (off). Turn it on for testing: remove the "# " from the
# 2 code lines marked [rate limit] below. Comment them out again afterwards.
# Gemini allows 15 calls a minute. Stay slightly below it.
# Calls over the limit wait their turn. Cached answers do not count.
# max_retries: how many times to try again when a call fails
gemini_options = {"max_retries": config.MAX_RETRIES}
# from langchain_core.rate_limiters import InMemoryRateLimiter  # [rate limit]
gemini_options["rate_limiter"] = InMemoryRateLimiter(requests_per_second=14 / 60, max_bucket_size=1)  # [rate limit]

main_model = init_chat_model(config.MAIN_MODEL, **gemini_options)
fallback_model = init_chat_model(config.FALLBACK_MODEL, **gemini_options)

# If the main model fails, LangChain automatically tries the fallback model
llm = main_model.with_fallbacks([fallback_model])

