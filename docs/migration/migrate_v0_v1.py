"""Migration script.
IMPORTANT: THIS SCRIPT FOR V0 TO V1.
"""

import json

from google.cloud import storage, secretmanager, compute_v1, tasks_v2, bigquery, datastore

# Open the CloudFormation stack in the AWS Management Console and copy the values from the Outputs tab.
# Key: DatabaseConversationTableNameXXXX
TABLE_NAME = "BedrockChatStack-DatabaseConversationTableXXXXX"
# Key: EmbeddingClusterNameXXX
SERVICE_NAME = "embedding-service"
REGION = "us-central1"
PROJECT_ID = "your-gcp-project-id"
# Key: EmbeddingTaskDefinitionNameXXX
TASK_DEFINITION_NAME = "BedrockChatStackEmbeddingTaskDefinitionXXXXX"
CONTAINER_NAME = "Container"  # No need to change
# Key: PrivateSubnetId0
SUBNETWORK = "projects/PROJECT_ID/regions/REGION/subnetworks/SUBNET_NAME"
# Key: EmbeddingTaskSecurityGroupIdXXX
NETWORK_TAGS = ["bedrock-chat-embedding"]  # BedrockChatStack-EmbeddingTaskSecurityGroupXXXXX

from google.cloud import datastore
client = datastore.Client()
table_kind = "Conversation"
table = client
ecs = boto3.client("ecs")

scan_kwargs = {
    "FilterExpression": "contains(SK, :substring)",
    "ExpressionAttributeValues": {":substring": "#BOT#"},
}

while True:
    response = table.scan(**scan_kwargs)

    if len(response["Items"]) == 0:
        print("  - No bots found in this scan.")
        has_more_scans = "LastEvaluatedKey" in response
        if not has_more_scans:
            print("All bots have been processed. No more scans needed.")
            break

        scan_kwargs["ExclusiveStartKey"] = response["LastEvaluatedKey"]
        continue

    # print("Bots found in this scan:")
    print(f"{len(response['Items'])} Bots found in this scan:")
    for item in response["Items"]:
        print(f"  - {item['Title']} ({item['SK']})")

    has_more_scans = "LastEvaluatedKey" in response

    if has_more_scans:
        user_input = input(
            f"\nStart embed tasks for these bots? There are more scans pending. (y/N): "
        )
    else:
        user_input = input(
            f"\nStart embed tasks for these bots? This is the last scan. (y/N): "
        )

    if user_input.lower() != "y":
        print("Skipped embed tasks for all bots in this scan.")
    else:
        for item in response["Items"]:
            pk = item["PK"]
            sk = item["SK"]

            payload = {
                "Keys": {
                    "PK": {"S": pk},
                    "SK": {"S": sk},
                },
            }

            from google.cloud import tasks_v2
client = tasks_v2.CloudTasksClient()
parent = client.queue_path(PROJECT_ID, LOCATION, QUEUE_ID)
task = {
    "name": client.task_path(PROJECT_ID, LOCATION, QUEUE_ID, "embed-" + str(uuid.uuid4())),
    "app_engine_http_request": {
        "http_method": "POST",
        "relative_uri": "/embed",
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload).encode(),
    },
}
response = client.create_task(parent=parent, task=task)
                cluster=CLUSTER_NAME,
                launchType="FARGATE",
                taskDefinition=TASK_DEFINITION_NAME,
                networkConfiguration={
                    "awsvpcConfiguration": {
                        "subnets": [SUBNET_ID],
                        "securityGroups": [SECURITY_GROUP_ID],
                        "assignPublicIp": "ENABLED",
                    }
                },
                overrides={
                    "containerOverrides": [
                        {
                            "name": CONTAINER_NAME,
                            "command": [
                                "-u",
                                "embedding/main.py",
                                json.dumps(payload["Keys"]),
                            ],
                        }
                    ]
                },
            )

            print(f"Started embed task for bot: {sk}")

    if not has_more_scans:
        print("All bots have been processed. No more scans needed.")
        break

    scan_kwargs["ExclusiveStartKey"] = response["LastEvaluatedKey"]
