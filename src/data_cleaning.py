import pandas as pd
import re


def clean_text(text):
    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9 ]", "", text)
    return text


def clean_dataset(path):
    df = pd.read_csv(path)
    df["clean_text"] = df["description"].apply(clean_text)
    df.to_csv("data/tickets_cleaned.csv", index=False)
    print("Data cleaned and saved to data/tickets_cleaned.csv")


if __name__ == "__main__":
    clean_dataset("data/tickets_raw.csv")
