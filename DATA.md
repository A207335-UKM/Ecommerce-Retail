# Shopee MY review coverage

The three [source files](https://huggingface.co/datasets/kensvin/shopee-malaysia-reviews/tree/62357c7c150222551356e3741e9a2c59ed987b13) supply annotated review texts. All splits are pooled for descriptive analysis. No model was trained or tested using this split structure.

| File | Input | Kept |
| --- | ---: | ---: |
| train.txt | 742 | 741 |
| dev.txt | 159 | 159 |
| test.txt | 160 | 160 |
| Total | 1,061 | 1,060 |

The source_split and source_line columns locate each one-based source record. The text_sha256 digest uses full text after case folding and whitespace normalization. Train line 516 repeats line 285. Distinct reviews can share a short phrase like “fast delivery”. Earlier truncated viewer records now have complete source annotations.

The workbook keeps annotated aspect and opinion phrases in token order. It omits full raw comments. Product categories are inferred from explicit clues in 145 records. The other 915 remain unknown. No product dates or verified buyer information are available.

A product review counts once if it has one or more NEG annotations. There are 394 negative opinions across 255 reviews. The embedding model selects one main topic per review. The offline snapshot ranks Delivery 51, Quality 48, Contents 46, Packaging 43, Fit 37, Other 11, Rewards 9, Interface 6 and Checkout 4. Ranking can vary slightly with numerical runtime differences.

Eight Google Play summaries join to local reviewer codes. View language and helpful votes are included. Holiday matching uses only these app dates within two days of a nationwide event. The fact table totals 1,068 rows, while the product card counts only 1,060. The app sample cannot establish causality.
