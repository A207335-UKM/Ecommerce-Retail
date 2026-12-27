# Shopee Malaysia feedback platform

TTTC3213 · Group 49

The pilot helps a seller prioritise product complaints and prepare support responses around nationwide holidays. It keeps undated product reviews separate from dated app summaries.

## Fresh GitHub Codespace

1. Select the group49/platform branch. Create a Linux Codespace with at least two cores and 8 GB RAM. Use the default Codespaces image with Docker already installed. Wait for the container to finish setting up. Keep all forwarded ports private. The supplied Shopee_MY_Data.xlsx must be in the project root. Only use a copy you are authorised to process.
2. In the repository root run the following commands. The first build downloads the service images, Python packages and a checksummed multilingual model. Initial downloads can take several minutes.

```bash
docker info --format '{{.ServerVersion}}'
bash setup.sh
docker compose ps
bash verify.sh
```

3. The verification script waits for Airflow, enables the daily schedule, starts a manual run, prints the five task states, checks the gold totals and analyst grants and probes Streamlit. An initial scheduled run can execute before the manual run. Wait for the run ID printed by the script. The live holiday API is required.
4. Open private port 8501 and refresh after the final task. Compare Near holiday with Outside. To view the DAG at private port 8080, use the standalone admin account. Retrieve the password privately with `docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt`. Never show credentials, raw text or aliases during recording.
5. For subsequent live demonstrations click Trigger in Airflow or use `bash demo.sh`. Inspect the current run before presenting results. Stop services with `docker compose stop` and stop the Codespace when finished. Daily runs require running services. Resume with `docker compose start`.

## What to check

The pilot uses the pinned Bitnami archive build of MinIO on an internal network. The build is for classroom use only. Review ongoing image support before any operational deployment.

The expected reference counts are 86 product reviews, 8 app summaries, 94 fact rows and 384 dimensions per vector. The source marks 20 product reviews with at least one negative opinion. The reference sample has three app summaries within two days of an all-jurisdiction holiday. These samples cannot establish a seasonal effect.

- MinIO stores unchanged XLSX and JSON input bytes by DAG run. Pandas profiles the sheets, quarantines 11 incomplete records, validates one-to-one app joins and removes identifiers.
- MiniLM embeds full text and the negative fragments where available. The closest of nine topic descriptions wins. PostgreSQL with pgvector stores both vectors. Compare 40 independently labelled examples using private evaluation/labels.csv and evaluation/predictions.csv with python evaluate.py. Keep both files outside version control. Never report prediction replay as accuracy.
- dbt builds three dimensions, one review fact and gold.summary. Inspect build_and_test for five models and 17 tests. The engineer owns the data. The analyst can read the summary only. The dashboard uses this restricted account.
- The Airflow DAG runs daily at 06:00 Asia/Kuala_Lumpur. Every task retries twice with two-minute delays. Use docker compose ps -a and the failed task log for diagnosis. An unavailable API or invalid input must fail the run. Do not present old results as a fresh build.
- To run the five input tests separately use a Python 3.11 virtual environment with pandas, numpy and openpyxl installed, then run python checks.py.

## Data terms and credits

The existing workbook contains derived annotated phrases from [kensvin](https://huggingface.co/datasets/kensvin/shopee-malaysia-reviews) (MIT listed), private group paraphrases from [Google Play](https://play.google.com/store/apps/details?id=com.shopee.my) under [Play terms](https://play.google.com/intl/en-us/about/play-terms/index.html) and pseudonymous reviewer records. No bulk collection or redistribution rights are assumed. The [2026 DyDxSoft API](https://malaysia-holiday.dydxsoft.my/api/v1/holidays?year=2026) is publicly accessible with rights reserved. Restrict the repository and storage to authorised course participants. Review retention after grading.

The group proposal and profiling notebook informed the checks and calendar method. Inference uses [multilingual MiniLM](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2). OpenAI Codex assisted with implementation, tests and documentation. Human evaluation and individual contribution records are maintained separately.
