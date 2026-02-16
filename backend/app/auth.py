import os

import requests
from jose import jwt
from google.auth import jwt as gcp_jwt
from google.auth.transport import requests as gcp_requests

PROJECT_ID = os.environ.get("GCP_PROJECT_ID", "")
IDENTITY_PLATFORM_AUDIENCE = f"https://identitytoolkit.googleapis.com/google.identity.identityplatform.v1.IDTokenService/GetToken"
CLIENT_EMAIL = os.environ.get("GCP_CLIENT_EMAIL", "")


def verify_token(token: str) -> dict:
    # Verify JWT token
    url = f"https://cognito-idp.{REGION}.amazonaws.com/{USER_POOL_ID}/.well-known/jwks.json"
    response = requests.get(url)
    keys = response.json()["keys"]
    header = jwt.get_unverified_header(token)
    key = [k for k in keys if k["kid"] == header["kid"]][0]
    # The JWT returned from the Identity Provider may contain an at_hash
    # jose jwt.decode verifies id_token with access_token by default if it contains at_hash
    # See : https://github.com/mpdavis/python-jose/blob/4b0701b46a8d00988afcc5168c2b3a1fd60d15d8/jose/jwt.py#L59
    # Since we are not using an access token in the app, skipping the verification of the at_hash.
    # so we will disable the verify_at_hash check.
    decoded = jwt.decode(
        token,
        key,
        algorithms=["RS256"],
        options={"verify_at_hash": False},
        audience=IDENTITY_PLATFORM_AUDIENCE,
    )
    return decoded
