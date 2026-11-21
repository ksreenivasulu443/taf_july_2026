
from src.utility.read_db_lib import read_table, df_write
from pyspark.sql import DataFrame, SparkSession


def generate_scd1_expected(
    spark: SparkSession,
    backup_table: str,
    source_table: str,
    primary_key: str = "CustomerID",
    expected_table: str = None,
    source_file: str = None
) -> DataFrame:

    # Read source and backup tables
    backup_df = read_table(spark, backup_table)
    source_df = read_table(spark, source_table)

    # Optional source file filter
    if source_file:
        source_df = source_df.filter(
            source_df["SourceFileName"] == source_file
        )

    columns = source_df.columns

    # New records
    new_records = source_df.join(
        backup_df.select(primary_key),
        on=primary_key,
        how="left_anti"
    )

    # Existing records received in current load
    update_records = source_df.join(
        backup_df.select(primary_key),
        on=primary_key,
        how="inner"
    )

    # Existing records not received in current load
    not_received = backup_df.join(
        source_df.select(primary_key),
        on=primary_key,
        how="left_anti"
    )

    # Generate expected data
    final_df = (
        new_records.select(*columns)
        .unionByName(update_records.select(*columns))
        .unionByName(not_received.select(*columns))
    )

    # Write expected data if table provided
    if expected_table:
        df_write(
            df=final_df,
            expected_table=expected_table
        )

    return final_df
