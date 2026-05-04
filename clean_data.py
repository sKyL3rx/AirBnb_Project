import pandas as pd

df = pd.read_csv("./data/listings.csv")

cols = [
    "id",
    "name",
    "neighbourhood_cleansed",
    "neighbourhood_group_cleansed",
    "latitude",
    "longitude",
    "room_type",
    "price",
    "minimum_nights",
    "number_of_reviews",
    "reviews_per_month",
    "availability_365",
    "review_scores_rating",
    "calculated_host_listings_count",
]

df = df[cols].copy()

df = df.rename(columns={
    "neighbourhood_cleansed": "neighbourhood",
    "neighbourhood_group_cleansed": "neighbourhood_group",
})

df['price'] = (
    df["price"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
)

df["price"] = pd.to_numeric(df["price"], errors="coerce")

df["reviews_per_month"] = df["reviews_per_month"].fillna(0)

df = df[df["price"] > 0]
df = df[df["price"] <= 1000]

df = df.dropna(subset=["latitude", "longitude"])

df.to_csv("data/airbnb_cleaned.csv", index=False)

print("Cleaned dataset saved as data/airbnb_cleaned.csv")
print(df.shape)
print(df[["price", "neighbourhood", "room_type", "availability_365"]].head())
print(df["price"].describe())