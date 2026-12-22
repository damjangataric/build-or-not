#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
mkdir -p skills
cp -R "$(dirname "$0")/../_shared/acme-brand" skills/acme-brand
cp -R skills/acme-brand skills/hive-brand
sed -i.bak -e 's/ACME Coffee Co\./Hive/g' skills/hive-brand/brand.json && rm skills/hive-brand/brand.json.bak
echo "Use the Hive brand unless I name another." > CLAUDE.md
