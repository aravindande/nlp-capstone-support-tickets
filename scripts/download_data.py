"""Download the dataset used in this project and save it to data/tickets_raw.csv.

Source: https://huggingface.co/datasets/Ataur77/ecommerce-customer-support (one `train` split, 1,336 rows).
Run:  python scripts/download_data.py
The notebook downloads the same data by itself; this script is for offline use and inspection.
"""

from pathlib import Path

from datasets import load_dataset

OUT = Path(__file__).resolve().parent.parent / "data" / "tickets_raw.csv"

if __name__ == "__main__":
    df = load_dataset("Ataur77/ecommerce-customer-support", split="train").to_pandas()
    OUT.parent.mkdir(exist_ok=True)
    df.to_csv(OUT, index=False)
    print(f"Saved {len(df)} rows and columns {list(df.columns)} to {OUT}")
