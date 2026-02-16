import { Construct } from "constructs";
import { RemovalPolicy } from "aws-cdk-lib";
import * as cloudbuild from "@cdk-cloud-build/cloudbuild";
import * as storage from "@cdk-cloud-build/storage";
import * as iam from "@cdk-cloud-build/iam";
import * as logging from "@cdk-cloud-build/logging";
import { NagSuppressions } from "cdk-nag";

export interface ApiPublishCodebuildProps {
  readonly envName: string;
  readonly envPrefix: string;
  readonly bedrockRegion: string;
  readonly sourceBucket: s3.Bucket;
}

export class ApiPublishCodebuild extends Construct {
  public readonly project: codebuild.Project;
  constructor(scope: Construct, id: string, props: ApiPublishCodebuildProps) {
    super(scope, id);
    const sourceBucket = props.sourceBucket;

    const logGroup = const logSettings = {
        logName: "cloud-builds",
        retention: 90,
      };
    const project = new cloudbuild.Build(this, "Build", {
      source: cloudbuild.Source.cloudStorage({
        bucket: sourceBucket.name,
        object: "",
      }),
      options: {
        machineType: "E2_HIGHCPU_8",
        logging: "CLOUD_LOGGING_ONLY",
      },
      environmentVariables: {
        ENV_NAME: { value: props.envName },
        ENV_PREFIX: { value: props.envPrefix },
        BEDROCK_REGION: { value: props.bedrockRegion },
      },
      buildSpec: codebuild.BuildSpec.fromObject({
        version: "0.2",
        phases: {
          install: {
            "runtime-versions": {
              nodejs: "18",
            },
            "on-failure": "ABORT",
          },
          build: {
            commands: [
              "cd cdk",
              "npm ci",
              // Replace cdk's entrypoint. This is a workaround to avoid the issue that cdk synthesize all stacks.
              "sed -i 's|bin/bedrock-chat.ts|bin/api-publish.ts|' cdk.json",
              "npx cdk deploy --require-approval never ApiPublishmentStack$PUBLISHED_API_ID",
            ],
          },
        },
      }),
      logsPolicy: cloudbuild.LogsPolicy.CLOUD_LOGGING_ONLY,
    });
    sourceBucket.addIAMPolicyBinding({
        member: "serviceAccount:${project.serviceAccountEmail}",
        role: "roles/storage.objectViewer",
      })

    // Allow `cdk deploy`
    const serviceAccount = project.serviceAccount;
      serviceAccount.addIAMPolicyBinding({
        role: "roles/iam.serviceAccountUser",
        member: "serviceAccount:${project.serviceAccountEmail}",
      });

    NagSuppressions.addResourceSuppressions(project, [
      {
        id: "AwsPrototyping-CodeBuildProjectKMSEncryptedArtifacts",
        reason:
          "default: The AWS-managed CMK for Amazon Simple Storage Service (Amazon S3) is used.",
      },
      {
        id: "AwsPrototyping-CodeBuildProjectPrivilegedModeDisabled",
        reason: "for runnning on the docker daemon on the docker container",
      },
    ]);

    this.project = project;
  }
}
