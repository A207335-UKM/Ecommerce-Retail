#!/usr/bin/env bash
set -eu
if [ ! -f .env ]; then
  umask 077
  for user in ADMIN ENGINEER ANALYST STORE; do
    echo "${user}_PASSWORD=$(openssl rand -hex 20)" >> .env
  done
fi
test -s Shopee_MY_Data.xlsx || { echo 'Missing authorised workbook at project root'; exit 1; }
docker compose build airflow
docker compose up -d --no-build
echo 'Next run bash verify.sh'
