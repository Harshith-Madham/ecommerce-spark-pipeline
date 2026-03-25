
from pyspark.sql import SparkSession


def main():
    spark = SparkSession.builder \
        .appName("EcommerceAnalytics") \
        .master("local[*]") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    print("=" * 60)
    print("SPARK SESSION CREATED SUCCESSFULLY")
    print("=" * 60)

    df = spark.read.csv(
        "data/raw/retail_2009_2010.csv",
        header=True,
        inferSchema=True
    )

    row_count = df.count()
    col_count = len(df.columns)
    print(f"\nDataset Shape: {row_count} rows x {col_count} columns")

    print("\nColumn Names and Data Types:")
    print("-" * 40)
    df.printSchema()

    print("First 10 Rows:")
    print("-" * 40)
    df.show(10, truncate=False)

    print("Basic Statistics:")
    print("-" * 40)
    df.describe().show()

    print("Null Values Per Column:")
    print("-" * 40)
    from pyspark.sql.functions import col, count, when
    null_counts = df.select(
        [count(when(col(c).isNull(), c)).alias(c) for c in df.columns]
    )
    null_counts.show()

    unique_countries = df.select("Country").distinct().count()
    print(f"Number of Unique Countries: {unique_countries}")

    unique_customers = df.select("Customer ID").distinct().count()
    print(f"Number of Unique Customers: {unique_customers}")

    spark.stop()
    print("\n" + "=" * 60)
    print("EXPLORATION COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
