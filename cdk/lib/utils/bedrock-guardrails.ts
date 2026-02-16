// GCP equivalent: Use Vertex AI Safety Settings or custom guardrail logic
// Replace AWS Bedrock guardrail thresholds with GCP-compatible safety thresholds
export enum SafetyThreshold {
  NONE = 'NONE',
  LOW = 'LOW',
  MEDIUM = 'MEDIUM',
  HIGH = 'HIGH'
}

export function getSafetyThreshold(inputParam: number | undefined): SafetyThreshold {
  if (inputParam === undefined) {
    return SafetyThreshold.NONE;
  }
  const threshold: { [key: number]: SafetyThreshold } = {
    0: SafetyThreshold.NONE,
    1: SafetyThreshold.LOW,
    2: SafetyThreshold.MEDIUM,
    3: SafetyThreshold.HIGH
  };
  return threshold[inputParam] || SafetyThreshold.NONE;
} {
  NONE = 'NONE',
  LOW = 'LOW',
  MEDIUM = 'MEDIUM',
  HIGH = 'HIGH'
}

export function getThreshold(inputParam: number | undefined): Threshold {
  if ( inputParam === undefined) {
    return Threshold.NONE;
  }
  const threshold: { [key: number]: Threshold } = {
    0: Threshold.NONE,
    1: Threshold.LOW,
    2: Threshold.MEDIUM,
    3: Threshold.HIGH
  };Threshold

  return threshold[inputParam] || Threshold.NONE;
}
