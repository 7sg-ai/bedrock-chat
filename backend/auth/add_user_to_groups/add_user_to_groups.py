import os
import json

from google.cloud import logging_v2, trace_v2
from google.cloud.logging_v2.handlers import CloudLoggingHandler
import google.cloud.logging as cloud_logging
import os
import json

PROJECT_ID: str = os.environ.get("GCP_PROJECT_ID")
IAM_ROLE_MAPPING: dict = json.loads(
    os.environ.get("IAM_ROLE_MAPPING", "{}")
)

logger = Logger()
tracer = Tracer()

cognito = boto3.client("cognito-idp")


@tracer.capture_lambda_handler
@logger.inject_lambda_context(log_event=True)
def handler(event: dict, context: LambdaContext) -> dict:
    user_name: str = event["userName"]
    user_attributes: dict = event["request"]["userAttributes"]

    trigger_source: str = event["triggerSource"]
    if trigger_source == "PostConfirmation_ConfirmSignUp":
        add_user_to_groups(USER_POOL_ID, user_name, AUTO_JOIN_USER_GROUPS)

    elif trigger_source == "PostAuthentication_Authentication":
        user_status: str = user_attributes["cognito:user_status"]
        if user_status == "FORCE_CHANGE_PASSWORD":
            add_user_to_groups(USER_POOL_ID, user_name, AUTO_JOIN_USER_GROUPS)

    return event


def add_user_to_groups(user_pool_id: str, username: str, groups: list[str]):
    for group in groups:
        logger.info(f"Adding user '{username}' to group '{group}'")
        client = iam_admin_v1.IAMClient()
project_id = os.environ.get('GCP_PROJECT_ID')
full_user_name = f"projects/{project_id}/users/{username}"
role_name = f"projects/{project_id}/roles/{group}" if group.startswith('roles/') else f"projects/{project_id}/roles/{group.replace('.', '_')}"

# Note: GCP uses roles, not groups directly; group mapping must be handled via IAM roles or custom logic
# This requires mapping groups to IAM roles and assigning via setIamPolicy or similar
# For simplicity, placeholder shown; actual implementation depends on auth strategy
