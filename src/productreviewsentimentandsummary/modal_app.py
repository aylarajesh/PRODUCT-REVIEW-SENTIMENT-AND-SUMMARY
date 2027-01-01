# Run once:  modal run src/productreviewsentimentandsummary/modal_app.py
# Deploy:    modal deploy src/productreviewsentimentandsummary/modal_app.py
# Stop:      modal app stop productreviewsentimentandsummary
import modal

app = modal.App("productreviewsentimentandsummary")

image = (
    modal.Image.debian_slim(python_version="3.11")
    .pip_install(
        "langchain>=1.7.0",
        "langchain-core>=1.9.0",
        "langchain-google-genai>=4.6.0",
        "python-dotenv>=1.0.0",
        "fastapi>=0.115.0",
        "gradio>=5.0.0",
    )
    .add_local_python_source("productreviewsentimentandsummary")
)

# Create this secret once in Modal:
#   modal secret create app-keys GEMINI_API_KEY=your_gemini1_key_here
secret = modal.Secret.from_name("app-keys")


@app.function(image=image, secrets=[secret], timeout=300)
def analyse_review(review: str) -> dict:
    # Imported here so it loads inside the container, after the secret is set
    from productreviewsentimentandsummary.pipeline import pipeline

    return pipeline.invoke({"review": review})


# The REST API from api.py
@app.function(image=image, secrets=[secret], timeout=300, max_containers=2)
@modal.concurrent(max_inputs=20)
@modal.asgi_app(requires_proxy_auth=True)  # callers must send a Modal proxy auth token
def api():
    from productreviewsentimentandsummary.api import api as web_api

    return web_api


# The web page from ui.py
# One container only: Gradio keeps each visitor's session in memory
@app.function(image=image, secrets=[secret], timeout=300, max_containers=1)
@modal.concurrent(max_inputs=20)
@modal.asgi_app()
def ui():
    import gradio as gr
    from fastapi import FastAPI

    from productreviewsentimentandsummary.ui import build_ui

    return gr.mount_gradio_app(FastAPI(), build_ui(), path="")


@app.local_entrypoint()
def main(review: str = "The phone looks good but battery drains quickly."):
    result = analyse_review.remote(review)
    for key, value in result.items():
        print(f"{key:18}: {value}")