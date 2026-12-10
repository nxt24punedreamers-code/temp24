from strands.models.bedrock import BedrockModel

# This workshop account's IAM policy denies Opus 5.5; Sonnet 5.5 via the
# cross-region inference profile is what's permitted here.
MODEL_ID = "global.anthropic.claude-sonnet-5-5"


def load_model(**overrides) -> BedrockModel:
    """Get Bedrock model client using IAM credentials."""
    return BedrockModel(model_id=overrides.pop("model_id", MODEL_ID), **overrides)
