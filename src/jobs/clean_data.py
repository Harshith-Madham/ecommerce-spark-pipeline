
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, when, trim, upper, round as spark_round, count


def main():
    spark = SparkSession.builder \
        .appName("EcommerceAnalytics") \
        .master("local[*]") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    print("=" * 60)
    print("STEP 3: DATA CLEANING PIPELINE")
    print("=" * 60)

    df = spark.read.csv(
        "data/raw/retail_2009_2010.csv",
        header=True,
        inferSchema=True
    )

    initial_count = df.count()
    print(f"\nRaw data rows: {initial_count}")

    df_clean = df.filter(col("Customer ID").isNotNull())
    after_null = df_clean.count()
    print(f"After removing null Customer IDs: {after_null} (removed {initial_count - after_null})")

    df_clean = df_clean.filter(~col("Invoice").startswith("C"))
    after_cancel = df_clean.count()
    print(f"After removing cancellations: {after_cancel} (removed {after_null - after_cancel})")

    df_clean = df_clean.filter(col("Quantity") > 0)
    after_qty = df_clean.count()
    print(f"After removing bad quantities: {after_qty} (removed {after_cancel - after_qty})")

    df_clean = df_clean.filter(col("Price") > 0)
    after_price = df_clean.count()
    print(f"After removing bad prices: {after_price} (removed {after_qty - after_price})")

    df_clean = df_clean.withColumn("Description", trim(col("Description")))
    df_clean = df_clean.withColumn("Country", trim(col("Country")))

    df_clean = df_clean.withColumn(
        "TotalAmount",
        spark_round(col("Quantity") * col("Price"), 2)
    )

    df_clean = df_clean.withColumn(
        "Customer ID",
        col("Customer ID").cast("integer")
    )

    final_count = df_clean.count()
    print(f"\n{'=' * 40}")
    print(f"CLEANING SUMMARY")
    print(f"{'=' * 40}")
    print(f"Original rows:  {initial_count}")
    print(f"Cleaned rows:   {final_count}")
    print(f"Rows removed:   {initial_count - final_count}")
    print(f"Removal rate:   {round((initial_count - final_count) / initial_count * 100, 1)}%")

    print(f"\nCleaned Data Schema:")
    df_clean.printSchema()

    print("Sample of Cleaned Data:")
    df_clean.show(10, truncate=False)

    print("Null Check on Cleaned Data:")
    null_check = df_clean.select(
        [count(when(col(c).isNull(), c)).alias(c) for c in df_clean.columns]
    )
    null_check.show()

    df_clean.toPandas().to_csv("data/processed/cleaned_retail.csv", index=False)
    print("Cleaned data saved to data/processed/cleaned_retail.csv")

    spark.stop()
    print("\n" + "=" * 60)
    print("DATA CLEANING COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
