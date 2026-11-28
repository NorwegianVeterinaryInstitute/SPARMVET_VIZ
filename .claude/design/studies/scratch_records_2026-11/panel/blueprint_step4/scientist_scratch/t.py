import polars as pl
df = pl.DataFrame({"id":["S1","S2 ","s3","S4",None],"x":[1.5,float("nan"),None,2.7,3.0],"k":[1,1,2,2,2]})
lf = df.lazy()
# 1 schema of filter x>2 : same schema, rows differ
print("plan filter:", lf.filter(pl.col("x")>2).collect_schema())
print("rows filter x>2:", lf.filter(pl.col("x")>2).collect()["id"].to_list(), "NaN counts as >2:", float("nan")>2, "polars:", df.filter(pl.col("x")>2).height)
print("filter x!=3:", df.filter(pl.col("x")!=3.0).height, "(null row dropped; nan kept)")
# 2 cast float->int
print("cast:", df.select(pl.col("x").cast(pl.Int64, strict=False)).to_series().to_list() if True else "")
try:
    print(df.select(pl.col("x").cast(pl.Int64)))
except Exception as e: print("cast strict error:", type(e).__name__, str(e)[:80])
print("plan cast:", lf.select(pl.col("x").cast(pl.Int64,strict=False)).collect_schema())
# 3 join multiplication
a = pl.DataFrame({"id":["A","B","C"],"v":[1,2,3]}).lazy()
b = pl.DataFrame({"id":["A","A","B","b ", None],"w":[1,2,3,4,5]}).lazy()
j = a.join(b,on="id",how="left")
print("plan join:", j.collect_schema())
print("rows a:",3," rows after:", j.collect().height)
j2=a.join(b,on="id",how="inner"); print("inner:", j2.collect().height)
# 4 dtype of key differs
c = pl.DataFrame({"id":[1,2,3]}).lazy()
try: print(a.join(c,on="id").collect_schema())
except Exception as e: print("join type mismatch at plan:", type(e).__name__)
# 5 pivot: schema depends on data
p = pl.DataFrame({"s":["a","a","b"],"g":["g1","g2","g1"],"v":[1,2,3]})
print("pivot cols:", p.pivot(on="g",index="s",values="v").columns, "-> columns come from data")
# 6 discrete numeric
print("int-coded cat dtype:", pl.DataFrame({"cluster":[1,2,3]}).schema)
# 7 sample/head preview vs full
big = pl.DataFrame({"g":["a"]*1000+["rare"]*2,"v":range(1002)})
print("head(100) groups:", big.head(100)["g"].unique().to_list(), " full:", big["g"].unique().to_list())
# 8 unique/sort tie order
print("sort ties stable?", pl.DataFrame({"a":[1,1,1],"b":[3,2,1]}).sort("a")["b"].to_list())
# 9 zero rows
print("zero rows after filter, schema kept:", lf.filter(pl.col("x")>99).collect().height, lf.filter(pl.col("x")>99).collect_schema().names())
# 10 string null/NaN compare
print("is_nan on null:", df.select(pl.col("x").is_nan()).to_series().to_list())
