"""Optional PySpark job: aggregate Parquet climate partitions."""
from pyspark.sql import SparkSession
from pyspark.sql.functions import avg

def main(path="data/parquet"):
    spark=SparkSession.builder.appName("ClimateAuditMVP").getOrCreate()
    try:
        df=spark.read.option("basePath",path).parquet(path)
        result=df.groupBy("region","decade").agg(
            avg("precipitation_mm").alias("mean_precipitation_mm"),
            avg("temperature_anomaly_c").alias("mean_temperature_anomaly_c"))
        result.orderBy("region","decade").show(50,truncate=False)
        result.coalesce(1).write.mode("overwrite").option("header",True).csv(
            "outputs/regional_climate_summary")
    finally: spark.stop()

if __name__=="__main__": main()
