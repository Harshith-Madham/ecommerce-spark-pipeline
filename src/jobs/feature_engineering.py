
from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, count, sum as spark_sum, avg, min as spark_min, max as spark_max,
    datediff, lit, when, month, year, dayofweek, hour,
    round as spark_round, countDistinct
)
from pyspark.sql.window import Window


def main():
    spark = SparkSession.builder \
        .appName("EcommerceAnalytics") \
        .master("local[*]") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    print("=" * 60)
    print("STEP 4: FEATURE ENGINEERING")
    print("=" * 60)

    # Load cleaned data
    df = spark.read.csv(
        "data/processed/cleaned_retail.csv",
        header=True,
        inferSchema=True
    )

    print(f"\nLoaded {df.count()} cleaned rows")

    # ========== PART 1: TIME-BASED FEATURES ==========
    print("\n--- Part 1: Time-Based Features ---")

    df = df.withColumn("Year", year(col("InvoiceDate")))
    df = df.withColumn("Month", month(col("InvoiceDate")))
    df = df.withColumn("DayOfWeek", dayofweek(col("InvoiceDate")))
    df = df.withColumn("Hour", hour(col("InvoiceDate")))

    print("Added Year, Month, DayOfWeek, Hour columns")
    df.select("InvoiceDate", "Year", "Month", "DayOfWeek", "Hour").show(5)

    # ========== PART 2: RFM ANALYSIS ==========
    print("\n--- Part 2: RFM Analysis (Recency, Frequency, Monetary) ---")

    # Use the latest date in dataset as reference point
    max_date = df.agg(spark_max("InvoiceDate")).collect()[0][0]
    print(f"Reference date (latest transaction): {max_date}")

    rfm = df.groupBy("Customer ID").agg(
        datediff(lit(max_date), spark_max("InvoiceDate")).alias("Recency"),
        countDistinct("Invoice").alias("Frequency"),
        spark_round(spark_sum("TotalAmount"), 2).alias("Monetary")
    )

    print("\nRFM Table (first 10 customers):")
    rfm.orderBy("Monetary", ascending=False).show(10)

    # ========== PART 3: CUSTOMER SEGMENTS ==========
    print("\n--- Part 3: Customer Segmentation ---")

    rfm = rfm.withColumn(
        "Segment",
        when((col("Recency") <= 30) & (col("Frequency") >= 10) & (col("Monetary") >= 1000), "Champion")
        .when((col("Recency") <= 60) & (col("Frequency") >= 5), "Loyal")
        .when((col("Recency") <= 30) & (col("Frequency") >= 1), "Recent")
        .when((col("Recency") <= 120) & (col("Frequency") >= 3), "Potential")
        .when(col("Recency") > 120, "At Risk")
        .otherwise("Needs Attention")
    )

    print("Customer Segment Distribution:")
    rfm.groupBy("Segment").agg(
        count("*").alias("CustomerCount"),
        spark_round(avg("Monetary"), 2).alias("AvgSpend"),
        spark_round(avg("Recency"), 0).alias("AvgRecency")
    ).orderBy("CustomerCount", ascending=False).show()

    # ========== PART 4: REVENUE BY COUNTRY ==========
    print("\n--- Part 4: Revenue by Country ---")

    country_revenue = df.groupBy("Country").agg(
        spark_round(spark_sum("TotalAmount"), 2).alias("TotalRevenue"),
        countDistinct("Customer ID").alias("UniqueCustomers"),
        countDistinct("Invoice").alias("TotalOrders")
    ).orderBy("TotalRevenue", ascending=False)

    print("Top 10 Countries by Revenue:")
    country_revenue.show(10)

    # ========== PART 5: MONTHLY REVENUE TREND ==========
    print("\n--- Part 5: Monthly Revenue Trend ---")

    monthly_revenue = df.groupBy("Year", "Month").agg(
        spark_round(spark_sum("TotalAmount"), 2).alias("MonthlyRevenue"),
        countDistinct("Customer ID").alias("ActiveCustomers"),
        countDistinct("Invoice").alias("TotalOrders")
    ).orderBy("Year", "Month")

    print("Monthly Revenue:")
    monthly_revenue.show(20)

    # ========== PART 6: TOP PRODUCTS ==========
    print("\n--- Part 6: Top 15 Products by Revenue ---")

    top_products = df.groupBy("StockCode", "Description").agg(
        spark_round(spark_sum("TotalAmount"), 2).alias("ProductRevenue"),
        spark_sum("Quantity").alias("TotalUnitsSold"),
        countDistinct("Customer ID").alias("UniqueCustomers")
    ).orderBy("ProductRevenue", ascending=False)

    top_products.show(15, truncate=False)

    # ========== SAVE ALL OUTPUTS ==========
    print("\n--- Saving Feature Outputs ---")

    rfm.toPandas().to_csv("output/rfm_analysis.csv", index=False)
    print("Saved: output/rfm_analysis.csv")

    country_revenue.toPandas().to_csv("output/country_revenue.csv", index=False)
    print("Saved: output/country_revenue.csv")

    monthly_revenue.toPandas().to_csv("output/monthly_revenue.csv", index=False)
    print("Saved: output/monthly_revenue.csv")

    top_products.limit(50).toPandas().to_csv("output/top_products.csv", index=False)
    print("Saved: output/top_products.csv")

    spark.stop()
    print("\n" + "=" * 60)
    print("FEATURE ENGINEERING COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
