from decimal import Decimal
from app.routes.schemas.base import BaseSchema
from app.repositories.models.common import Float


class VertexAIGuardrailsInput(BaseSchema):
    is_guardrail_enabled: bool
    hate_content_threshold: int
    harassment_threshold: int
    sexual_content_threshold: int
    dangerous_content_threshold: int
    grounding_threshold: Float
    relevance_threshold: Float
    guardrail_resource_name: str  # Format: projects/{project}/locations/{location}/guardrails/{guardrail}
    guardrail_version: str


class VertexAIGuardrailsOutput(BaseSchema):
    is_guardrail_enabled: bool
    hate_content_threshold: int
    harassment_threshold: int
    sexual_content_threshold: int
    dangerous_content_threshold: int
    grounding_threshold: Float
    relevance_threshold: Float
    guardrail_resource_name: str
    guardrail_version: str
