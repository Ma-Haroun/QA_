import pandas as pd
import plotly.express as px

def dataset_overview(df):
    return {"rows": int(df.shape[0]), "columns": int(df.shape[1]),
            "duplicates": int(df.duplicated().sum())}

def clean_dataset(df, missing_strategy, remove_duplicates=True):
    out = df.copy()
    if missing_strategy == "Drop rows with missing values":
        out = out.dropna()
    elif missing_strategy == "Fill numeric with median / categorical with mode":
        for col in out.columns:
            if pd.api.types.is_numeric_dtype(out[col]):
                if out[col].notna().any():
                    out[col] = out[col].fillna(out[col].median())
            else:
                mode = out[col].mode(dropna=True)
                if len(mode):
                    out[col] = out[col].fillna(mode.iloc[0])
    if remove_duplicates:
        out = out.drop_duplicates()
    return out

def make_chart(df, column, chart_type, title):
    if chart_type in ("histogram", "cgpa"):
        return px.histogram(df, x=column, title=title, nbins=20)
    if chart_type in ("bar chart", "bar"):
        counts = df[column].astype(str).value_counts().head(20).reset_index()
        counts.columns = [column, "count"]
        return px.bar(counts, x=column, y="count", title=title)
    if chart_type in ("box plot", "box"):
        return px.box(df, y=column, title=title)
    if chart_type == "count":
        counts = df[column].astype(str).value_counts().reset_index()
        counts.columns = [column, "count"]
        return px.bar(counts, x=column, y="count", title=title)
    return px.histogram(df, x=column, title=title)
