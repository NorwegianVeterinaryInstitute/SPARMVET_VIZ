import polars as pl, datetime as dt, json
from utils import join_keys
L=pl.DataFrame({"k":["2026-01-02","2026-1-3"],"a":[1,2]})
R=pl.DataFrame({"k":["02/01/2026","03/01/2026"],"b":[1,2]})
print("date strings parse:", L.with_columns(pl.col("k").str.to_date(strict=False)).to_dicts())
print(R.with_columns(pl.col("k").str.to_date("%d/%m/%Y")).to_dicts())
# Date vs Datetime join
D=pl.DataFrame({"k":[dt.date(2026,1,2)]}); T=pl.DataFrame({"k":[dt.datetime(2026,1,2,0,0)]})
try: print(D.join(T,on="k"))
except Exception as e: print("date-datetime join:",type(e).__name__,str(e)[:90])
print("date->str",D.cast({"k":pl.String}).item(),"| datetime->str",T.cast({"k":pl.String}).item())
tz=pl.DataFrame({"k":[dt.datetime(2026,3,29,1,30,tzinfo=dt.timezone.utc)]}).with_columns(pl.col("k").dt.convert_time_zone("Europe/Oslo"))
print("tz",tz.schema,tz.cast({"k":pl.String}).item())
# DST ambiguity
# bool key
B=pl.DataFrame({"k":[True,False,None],"v":[1,2,3]}); print("bool str",B.cast({"k":pl.String})["k"].to_list(), "json",json.dumps(True))
print("bool join null:",B.join(B,on="k").height)
# int
print("int with zeros:",pl.Series(["007","7","7.0"]).cast(pl.Int64,strict=False).to_list())
# float
print("float key",pl.DataFrame({"k":[0.1+0.2,0.3]}).join(pl.DataFrame({"k":[0.3]}),on="k").height, 0.1+0.2==0.3)
print("float->str",pl.Series([1.0,1e16,0.1+0.2]).cast(pl.String).to_list())
# audit: value from user as string vs Date col
print("date col == '2026-01-02':", D.filter(pl.col("k")==pl.lit("2026-01-02")).height if True else "")
print("date in list of strings:")
try: print(D.filter(pl.col("k").is_in(["2026-01-02"])).height)
except Exception as e: print(type(e).__name__,str(e)[:80])
# Int key cast in categorical audit
print("join types:", join_keys.join_key_problem(L.schema,D.schema,["k"],["k"]) if hasattr(join_keys,'join_key_problem') else '')
# duplicates / null keys
print("null key join",pl.DataFrame({"k":[None,"a"]}).join(pl.DataFrame({"k":[None,"a"]}),on="k").height)
