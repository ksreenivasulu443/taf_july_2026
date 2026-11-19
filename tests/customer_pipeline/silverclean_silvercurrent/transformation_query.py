from src.utility.read_db_lib import read_table,df_write
import os
from pyspark.sql import SparkSession

jar_path = r"C:\Users\Haritha\PycharmProjects\taf_july_2026\jars\mssql-jdbc-13.4.0.jre11.jar"

# Initialize Spark session
spark = SparkSession.builder.master("local[1]") \
        .appName("pytest_framework") \
        .config("spark.jars", jar_path) \
        .config("spark.driver.extraClassPath", jar_path) \
        .config("spark.executor.extraClassPath", jar_path) \
        .getOrCreate()



silver_current_backup = read_table(
        spark,
        '[silver].[Customer_Current_BKP]'
    )

silver_clean = read_table(
        spark,
        '[silver].[Customer_Clean]'
    )

    # silver_clean = silver_clean.filter(
    #     "SourceFileName='customer_28052026.csv'"
    # )

columns = silver_clean.columns

new_records = silver_clean.join(
        silver_current_backup,
        on='CustomerID',
        how='left_anti'
    )

update_records = silver_clean.join(
        silver_current_backup.select('CustomerID'),
        on='CustomerID',
        how='inner'
    )

not_received = silver_current_backup.join(
        silver_clean,
        on='CustomerID',
        how='left_anti'
    )

final_df = (
        new_records.select(*columns)
        .union(update_records.select(*columns))
        .union(not_received.select(*columns))
    )

print("Final Data")

final_df.show()

df_write(
        df=final_df,
        expected_table='[silver].[Customer_Clean_expectd]'
    )
