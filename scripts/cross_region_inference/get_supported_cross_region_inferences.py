import json

from google.oauth2 import service_account
import googleapiclient.discovery

# Definition of supported base models
supported_base_models = {
    # GCP Vertex AI model names (e.g., from https://cloud.google.com/vertex-ai/docs/generative-ai/llm/model-reference)
    "claude-3-haiku@20240307": "claude-v3-haiku",
    "claude-3-5-haiku@20241022": "claude-v3.5-haiku",
    "claude-3-5-sonnet@20240620": "claude-v3.5-sonnet",
    "claude-3-5-sonnet-v2@20241022": "claude-v3.5-sonnet-v2",
    "claude-3-opus@20240229": "claude-v3-opus",
    "claude-3-7-sonnet@20250219": "claude-v3.7-sonnet",
    "claude-4-opus@20250514": "claude-v4-opus",
    "claude-4-sonnet@20250514": "claude-v4-sonnet",
    "mistral-large@2407": "mistral-large-2",
    "mistral-large@2402": "mistral-large",
    "mistral-7b-instruct@002": "mistral-7b-instruct",
    "mixtral-8x7b-instruct@001": "mixtral-8x7b-instruct",
    "llama3-3-70b-instruct@001": "llama3-3-70b-instruct",
    "llama3-2-90b-instruct@001": "llama3-2-90b-instruct",
    "llama3-2-11b-instruct@001": "llama3-2-11b-instruct",
    "llama3-2-3b-instruct@001": "llama3-2-3b-instruct",
    "llama3-2-1b-instruct@001": "llama3-2-1b-instruct",
}

# Region definitions
regions = {
    # US
    "us-central1": {"area": "us", "models": []},
    "us-east1": {"area": "us", "models": []},
    "us-west1": {"area": "us", "models": []},
    # EU
    "europe-west1": {"area": "eu", "models": []},
    "europe-west2": {"area": "eu", "models": []},
    "europe-west3": {"area": "eu", "models": []},
    "europe-north1": {"area": "eu", "models": []},
    # APAC
    "asia-northeast1": {"area": "apac", "models": []},
    "asia-northeast2": {"area": "apac", "models": []},
    "asia-southeast1": {"area": "apac", "models": []},
    "asia-south1": {"area": "apac", "models": []},
}


def parse_gcp_model_name(model_name):
    """Extract model ID from full resource name or handle short name"""
    if '/' in model_name:
        # Full resource name: projects/.../models/MODEL_ID
        return model_name.split('/')[-1]
    return model_name


def list_inference_profiles_for_region(region):
    """Get inference profiles for the specified region"""
    from google.auth import default
    credentials, _ = default()
    credentials = service_account.Credentials.from_service_account_file('path/to/service-account.json')
    vertex_ai_client = googleapiclient.discovery.build(
        'aiplatform', 'v1', credentials=credentials, static_discovery=False
    )

    try:
        # GCP equivalent: list models in a region for a project
        parent = f"projects/{project_id}/locations/{region}"
        response = vertex_ai_client.projects().locations().models().list(
            parent=parent,
            filter="display_name:*",
            pageSize=1000
        ).execute()
        return response.get('models', [])
    except Exception as e:
        print(f"Error in region {region}: {e}")
        return []


import os

def main():
    """Main function"""
    project_id = os.getenv('GCP_PROJECT_ID')
    if not project_id:
        raise ValueError('GCP_PROJECT_ID environment variable is required')
    for region in regions.keys():
        # Call ListInferenceProfilesCommand API in the region
        profiles = list_inference_profiles_for_region(region)

        for profile in profiles:
            if profile.get("status") == "ACTIVE":
                profileModelId = profile.get("inferenceProfileId", [])
                # Split inference profile
                # For example "us.amazon.nova-pro-v1:0" to ["us", "amazon.nova-pro-v1:0"]
                area, modelId = split_inference_profiles_id(profileModelId)
                if modelId in supported_base_models and area == regions[region]["area"]:
                    model = supported_base_models[modelId]
                    # Append only matched model ids
                    regions[region]["models"].append(model)

        # Sort models
        regions[region]["models"].sort()

    print(json.dumps(regions, indent=4))


if __name__ == "__main__":
    main()
