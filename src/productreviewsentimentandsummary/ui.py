import gradio as gr

from productreviewsentimentandsummary.pipeline import pipeline


def build_ui():
    def check_review(review):
        if not review.strip():
            raise gr.Error("Please type a review first")

        ticket = pipeline.invoke(
            {"review": review},
            config={"metadata": {"langfuse_tags": ["gradio"]}},
        )

        # 1. Predicted Sentiment Classification
        sentiment = str(ticket.get("sentiment", "N/A"))

        # 2. Numeric Sentiment Score (0.0 to 1.0)
        score = str(ticket.get("sentiment_score", ticket.get("score", "N/A")))

        # 3. Extracted Key Facts & Points
        raw_points = ticket.get("key_points", ticket.get("topics", []))
        if isinstance(raw_points, list):
            key_points = "\n".join(f"- {p}" for p in raw_points) if raw_points else "N/A"
        else:
            key_points = str(raw_points) if raw_points else "N/A"

        # 4. One-Sentence Executive Summary (falls back to reply if summary is empty)
        summary = str(ticket.get("summary") or ticket.get("reply") or "N/A")

        return sentiment, score, key_points, summary

    demo = gr.Interface(
        fn=check_review,
        inputs=gr.Textbox(
            label="Product Review",
            placeholder="Type or paste a product review here...",
            lines=5,
            max_length=5000,
        ),
        outputs=[
            gr.Textbox(label="Predicted Sentiment Classification"),
            gr.Textbox(label="Numeric Sentiment Score (0.0 to 1.0)"),
            gr.TextArea(label="Extracted Key Facts & Points", lines=4),
            gr.Textbox(label="One-Sentence Executive Summary"),
        ],
        title="Product Review Sentiment & Summary Analyzer",
        examples=[
            ["Superb phone! Battery easily lasts a full day and the camera is excellent. Very happy with my purchase."],
            ["Terrible customer service and the screen arrived cracked. Do not buy."],
            ["The design is wonderful, but the performance is incredibly sluggish."],
        ],
        cache_examples=False,
        flagging_mode="never",
    )
    return demo


def main():
    # Set share=False to remove the "Could not create share link" warning locally
    build_ui().launch(share=True)


if __name__ == "__main__":
    main()