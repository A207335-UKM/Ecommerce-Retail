"""Verify workbook rows against the pinned public product annotation files."""
from pathlib import Path
from urllib.request import urlopen
import ast
import hashlib
import pandas as pd

REVISION = "62357c7c150222551356e3741e9a2c59ed987b13"
BASE = "https://huggingface.co/datasets/kensvin/shopee-malaysia-reviews/resolve/" + REVISION
FILES = {
    "train":"3dae72111b3b70897c760dcdbb38fa3c488d5316e91a55abbdb3c2fcc27ea8f4",
    "dev":"4771ef53075be8f52e4325d76a5408ef740ecfc1685fabd42f001bc7e534c396",
    "test":"30ea4633326d6a04d3691f5d02860e3230b443b89c2727217269397185d3d9ed"
}

def verify(fetch):
    sheets = pd.read_excel(Path(__file__).with_name("Shopee_MY_Data.xlsx"),sheet_name=None)
    kept = {(r.source_split,r.source_line):r for r in sheets["Products"].itertuples()}
    skipped = {(r.source_split,r.source_line) for r in sheets["Exclusions"].itertuples()}
    seen = set()
    for split,checksum in FILES.items():
        data = fetch(split)
        if hashlib.sha256(data).hexdigest()!=checksum:
            raise ValueError("Source file changed " + split)
        for line,record in enumerate(data.decode().splitlines(),1):
            text,labels = record.rsplit("####",1)
            tokens = text.split()
            digest = hashlib.sha256(" ".join(text.casefold().split()).encode()).hexdigest()
            if digest in seen:
                skipped.remove((split,line))
                continue
            seen.add(digest)
            r = kept.pop((split,line))
            ann = ast.literal_eval(labels)
            phrases = " | ".join(" ".join(tokens[i] for i in sorted(x+y)) for x,y,z in ann)
            counts = [sum(z==key for x,y,z in ann) for key in ("POS","NEU","NEG")]
            if (digest!=r.text_sha256 or len(tokens)!=r.tokens or phrases.lower()!=r.aspect_opinion_text.lower()
                or ann!=ast.literal_eval(r.source_annotations) or counts!=[r.pos,r.neu,r.neg]):
                raise ValueError(f"Review mismatch in {split} line {line}")
    if kept or skipped or len(seen)!=1060:
        raise ValueError("Workbook coverage mismatch")
    print("Verified 1,060 product records and one duplicate against the pinned release.")

if __name__=="__main__":
    def download(split):
        with urlopen(f"{BASE}/{split}.txt",timeout=60) as stream:
            return stream.read()
    verify(download)
