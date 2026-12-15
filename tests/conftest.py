from pathlib import Path

import pandas as pd
import pytest

DATA = Path(__file__).parent / "data"


@pytest.fixture
def data_dir() -> Path:
    return DATA


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA / name)


@pytest.fixture
def two_groups():
    df = load("clean_two_groups.csv")
    return df.loc[df.group == "A", "score"], df.loc[df.group == "B", "score"]
