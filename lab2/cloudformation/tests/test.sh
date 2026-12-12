#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CFN_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

echo "=== 1. Validate parameters.json syntax ==="
python3 -c "import json, sys; json.load(open(sys.argv[1]))" "${CFN_DIR}/parameters.json"
echo "OK: parameters.json is valid JSON."

echo "=== 2. Validate CloudFormation YAML templates ==="
TEMPLATES=(
  "${CFN_DIR}/main.yaml"
  "${CFN_DIR}/modules/vpc.yaml"
  "${CFN_DIR}/modules/nat-gateway.yaml"
  "${CFN_DIR}/modules/route-tables.yaml"
  "${CFN_DIR}/modules/security-groups.yaml"
  "${CFN_DIR}/modules/ec2.yaml"
)

for tpl in "${TEMPLATES[@]}"; do
  if [[ ! -s "${tpl}" ]]; then
    echo "FAIL: ${tpl} is missing or empty."
    exit 1
  fi
  echo "OK: ${tpl} exists and is non-empty."
done

if command -v cfn-lint >/dev/null 2>&1; then
  echo "=== 3. Running cfn-lint ==="
  cfn-lint "${TEMPLATES[@]}"
else
  echo "SKIP: cfn-lint not installed."
fi

if command -v aws >/dev/null 2>&1 && aws sts get-caller-identity >/dev/null 2>&1; then
  echo "=== 4. Running aws cloudformation validate-template ==="
  for tpl in "${TEMPLATES[@]}"; do
    aws cloudformation validate-template --template-body "file://${tpl}" >/dev/null
    echo "OK: aws validate-template passed for ${tpl}"
  done
else
  echo "SKIP: AWS credentials not configured; skipping aws cloudformation validate-template."
fi

echo "All CloudFormation checks completed."
