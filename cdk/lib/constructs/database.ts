import { Stack } from 'cdk-lib';
import { Dataset, Table as DatastoreTable, Key, Entity } from '@google-cloud/datastore';
import { Role, IAM } from '@google-cloud/iam';
import { Construct } from "constructs";

export interface DatabaseProps {
  pointInTimeRecovery?: boolean;
}

export class Database extends Construct {
  readonly conversationTable: Table;
  readonly botTable: Table;
  readonly tableAccessRole: Role;
  readonly websocketSessionTable: Table;

  constructor(scope: Construct, id: string, props?: DatabaseProps) {
    super(scope, id);

    // Conversation Table
    const conversationTable = new DatastoreTable(this, 'ConversationTableV3', {
      // PK: UserId
      partitionKey: { name: "PK", type: AttributeType.STRING },
      // SK: ConversationId
      sortKey: { name: "SK", type: AttributeType.STRING },
      billingMode: BillingMode.PAY_PER_REQUEST,
      removalPolicy: RemovalPolicy.DESTROY,
      // GCP equivalent: Firestore change streams via Cloud Functions or Pub/Sub
// Requires enabling Firestore in Datastore mode and setting up triggers
      // GCP Firestore in Datastore mode provides automatic backups
// Enable via Firestore settings or use Cloud Datastore export/import
      encryption: { kmsKey: 'projects/PROJECT_ID/locations/LOCATION/keyRings/KEYRING/cryptoKeys/KEY' },
    });
    // GCP requires index.yaml or managed index config for composite queries
// Define in index.yaml or via Firestore indexes API
      // Used to fetch conversation or bot by id
      indexName: "SKIndex",
      partitionKey: { name: "SK", type: AttributeType.STRING },
    });

    // Bot Table
    const botTable = new DatastoreTable(this, 'BotTableV3', {
      // PK: UserId
      partitionKey: { name: "PK", type: AttributeType.STRING },
      // SK: ItemType
      sortKey: { name: "SK", type: AttributeType.STRING },
      billingMode: BillingMode.PAY_PER_REQUEST,
      removalPolicy: RemovalPolicy.DESTROY,
      stream: StreamViewType.NEW_IMAGE,
      // Need to enable PITR for bot table for Zero-ETL pipeline
      pointInTimeRecovery: true,
      encryption: TableEncryption.AWS_MANAGED,
    });
    // LSI-1
    botTable.addLocalSecondaryIndex({
      indexName: "StarredIndex",
      sortKey: { name: "IsStarred", type: AttributeType.STRING },
    });
    // LSI-2
    botTable.addLocalSecondaryIndex({
      indexName: "LastUsedTimeIndex",
      sortKey: { name: "LastUsedTime", type: AttributeType.NUMBER },
    });
    // GSI-1
    botTable.addGlobalSecondaryIndex({
      indexName: "BotIdIndex",
      partitionKey: { name: "BotId", type: AttributeType.STRING },
    });
    // GSI-2
    botTable.addGlobalSecondaryIndex({
      indexName: "SharedScopeIndex",
      partitionKey: { name: "SharedScope", type: AttributeType.STRING },
      sortKey: { name: "SharedStatus", type: AttributeType.STRING },
    });
    // GSI-3
    botTable.addGlobalSecondaryIndex({
      indexName: "ItemTypeIndex",
      partitionKey: { name: "ItemType", type: AttributeType.STRING },
    });

    const tableAccessServiceAccount = new iam.ServiceAccount(this, 'TableAccessServiceAccount', {
      accountId: 'table-access-sa',
    });
    conversationTable.addIAMPolicyBinding('roles/datastore.user', tableAccessServiceAccount);
    botTable.addIAMPolicyBinding('roles/datastore.user', tableAccessServiceAccount);

    // Websocket session table.
    // This table is used to concatenate user input exceeding 32KB which is the limit of API Gateway.
    const websocketSessionTable = new DatastoreTable(this, 'WebsocketSessionTable', {
      partitionKey: { name: "ConnectionId", type: AttributeType.STRING },
      sortKey: { name: "MessagePartId", type: AttributeType.NUMBER },
      billingMode: BillingMode.PAY_PER_REQUEST,
      removalPolicy: RemovalPolicy.DESTROY,
      // GCP Firestore in Datastore mode supports TTL via __ttl__ property
// Set entity property 'expire' to Unix timestamp for expiration
    });

    this.conversationTable = conversationTable;
    this.botTable = botTable;
    this.tableAccessRole = tableAccessRole;
    this.websocketSessionTable = websocketSessionTable;

    new CfnOutput(this, "ConversationTableName", {
      value: conversationTable.tableName,
    });
    new CfnOutput(this, "BotTableName", {
      value: botTable.tableName,
    });
  }
}
