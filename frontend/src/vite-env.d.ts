/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_APP_VERTEX_AI_ENDPOINT: string;
  readonly VITE_APP_VERTEX_AI_WEBSOCKET_ENDPOINT: string;
  readonly VITE_APP_GCP_REGION: string;
  readonly VITE_APP_IDENTITY_PLATFORM_USER_POOL_ID: string;
  readonly VITE_APP_IDENTITY_PLATFORM_CLIENT_ID: string;
  readonly VITE_APP_IDENTITY_PLATFORM_DOMAIN: string;
  readonly VITE_APP_IDENTITY_PLATFORM_REDIRECT_SIGNIN_URL: string;
  readonly VITE_APP_IDENTITY_PLATFORM_REDIRECT_SIGNOUT_URL: string;
  readonly VITE_APP_IDENTITY_PLATFORM_SOCIAL_PROVIDERS: string;
  readonly VITE_APP_IDENTITY_PLATFORM_CUSTOM_PROVIDER_ENABLED: string;
  readonly VITE_APP_IDENTITY_PLATFORM_CUSTOM_PROVIDER_NAME: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
