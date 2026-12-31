# Shopee Malaysia feedback platform

TTTC3213 · Group 49

## Product categories and reviewer profiles

The original sample covers **mixed merchandise** and feedback about the Shopee Malaysia app. It supports a seller's review of complaint topics and support questions around nationwide holidays. A separate **clothing simulation** tests category filters and reviewer profiles with repeat customers.

| Scope | Reviews | Product details | Reviewer information |
| --- | ---: | --- | --- |
| Original products | 86 | 22 inferred from phrases, 64 unknown | Unavailable |
| Original app | 8 | Shopee MY app | Local display code, interface language and helpful votes |
| Simulated clothing | 2,000 | 8 types, 80 fictional items and 6 garment sizes | 400 fictional profiles with age bands and regions |

The pipeline processes 2,094 records. Only the 94 original records contribute to the findings. The 11 incomplete product annotations remain in Exclusions. There is no verified link between product reviewers and app reviewers.

The original complaints include six Fit and five Contents cases out of 20 reviews with negative opinions. The Fit topic also captures non-clothing size issues. It cannot establish that a product is apparel. In the workbook, P21 mentions a shirt, P42 mentions heels and P17 mentions books. A comment about delivery alone stays Unknown.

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
4. Open private port 8501 and refresh after the final task. Compare Near holiday with Outside. To view the DAG at private port 8080, use the standalone admin account. Retrieve the password privately with `docker compose exec airflow cat /opt/airflow/standalone_admin_password.txt`. Keep credentials private. Expand User comments and product details below the original charts. Choose Dresses to see 245 simulated examples. Search by comment or local code.
5. For subsequent live demonstrations click Trigger in Airflow or use `bash demo.sh`. Inspect the current run before presenting results. Stop services with `docker compose stop` and stop the Codespace when finished. Daily runs require running services. Resume with `docker compose start`.

## Verification and data boundaries

- MinIO stores the workbook and live calendar by run. The profiler reports input counts, missing cells and duplicates. Checks reject orphaned profiles, invalid ratings, inconsistent class evidence and mixed source labels.
- The Airflow DAG runs at 06:00 Kuala Lumpur time with two retries at two-minute intervals. PostgreSQL stores two 384-dimensional vectors per record. For original products, negative phrases take priority for topic matching. Product types come from explicit phrases or the simulation design.
- dbt builds six models and runs 18 tests. A successful build reports 24 passes. The analyst can read gold.summary and gold.review_profiles. The profile table includes cleaned opinion phrases, app summaries and simulated comments. It excludes vectors and source aliases. Five forbidden operations are checked.
- Run `python checks.py` for nine input tests. The profiling notebook reads the revised workbook. The original 40-row agreement exercise applies only to the pilot. Keep the evaluation files private.
- The clothing simulation has no evidential value for customer behaviour. See [Data dictionary](DATA.md) for fields, missing values and source limitations.

## Data terms and credits

The existing workbook contains derived annotated phrases from [kensvin](https://huggingface.co/datasets/kensvin/shopee-malaysia-reviews) (MIT listed), private group paraphrases from [Google Play](https://play.google.com/store/apps/details?id=com.shopee.my) under [Play terms](https://play.google.com/intl/en-us/about/play-terms/index.html) and local reviewer display codes. No bulk collection or redistribution rights are assumed. The [2026 DyDxSoft API](https://malaysia-holiday.dydxsoft.my/api/v1/holidays?year=2026) is publicly accessible with rights reserved. Restrict the repository and storage to authorised course participants. Review retention after grading.

Inference uses [multilingual MiniLM](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2).
