# Dictionary mapping full US state names to 2-character abbreviations
import pandas as pd


MY_STATE_MAPPING = {     
    "Alabama": "AL",
    "Alaska": "AK",
    "Arizona": "AZ",
    "Arkansas": "AR",
    "California": "CA",
    "Colorado": "CO",
    "Connecticut": "CT",
    "Delaware": "DE",
    "Florida": "FL",
    "Georgia": "GA",
    "Hawaii": "HI",
    "Idaho": "ID",
    "Illinois": "IL",
    "Indiana": "IN",
    "Iowa": "IA",
    "Kansas": "KS",
    "Kentucky": "KY",
    "Louisiana": "LA",
    "Maine": "ME",
    "Maryland": "MD",
    "Massachusetts": "MA",
    "Michigan": "MI",
    "Minnesota": "MN",
    "Mississippi": "MS",
    "Missouri": "MO",
    "Montana": "MT",
    "Nebraska": "NE",
    "Nevada": "NV",
    "New Hampshire": "NH",
    "New Jersey": "NJ",
    "New Mexico": "NM",
    "New York": "NY",
    "North Carolina": "NC",
    "North Dakota": "ND",
    "Ohio": "OH",
    "Oklahoma": "OK",
    "Oregon": "OR",
    "Pennsylvania": "PA",
    "Rhode Island": "RI",
    "South Carolina": "SC",
    "South Dakota": "SD",
    "Tennessee": "TN",
    "Texas": "TX",
    "Utah": "UT",
    "Vermont": "VT",
    "Virginia": "VA",
    "Washington": "WA",
    "West Virginia": "WV",
    "Wisconsin": "WI",
    "Wyoming": "WY",
    "District of Columbia": "DC",
    "American Samoa": "AS",
    "Guam": "GU",
    "Northern Mariana Islands": "MP",
    "Puerto Rico": "PR",
    "United States Minor Outlying Islands": "UM",
    "Virgin Islands, U.S.": "VI",
}

def normalize_column_names(df):
    df = df.copy()
    df.columns = (
        df.columns.str.lower()
        .str.strip()
        .str.replace(" ", "_", regex=False)
    )
    return df

def clean_currency(series):      
    df = series.astype("string").str.replace("$", "", regex=False)     
    return df 

def map_states(series):
    return (
        series.astype("string")
        .str.strip()
        .str.title()
        .map(MY_STATE_MAPPING)
        .fillna(series)
    )

def calculate_order_totals(df):
    df = df.copy()
    df["discount"] = (
        df["list_price"] * df["discount_percent"] * 0.01
    ).round(2)

    df["sale_price"] = (df["list_price"] - df["discount"]).round(2)
    df["profit"] = (df["sale_price"] - df["cost_price"]).round(2)
    df["total_price"] = (df["sale_price"] * df["quantity"]).round(2)
    df["total_discount"] = (df["discount"] * df["quantity"]).round(2)
    return df