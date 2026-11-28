import polars as pl
d=pl.read_csv("assets/test_data/2_VIGAS-P_ST22_dummy/test_data_VIGAS_VirulenceFinder_20260307_105756.tsv",separator="\t",infer_schema_length=0)

c=["virulence_finder_virulencegenes_proteinname"]
lk=pl.read_csv("assets/ref_data/Virulence_genes_APEC/Virulence_genes_APEC.tsv",separator="\t",infer_schema_length=0)
vf=(d.select("sample_id",pl.col(c[0]).alias("r")).with_columns(pl.col("r").str.split(",")).explode("r")
 .with_columns(pl.col("r").str.strip_chars(' \t\n\r"').str.splitn(": ",2).alias("p")).unnest("p").rename({"field_0":"VF_gene"}).unique())
print(vf.height, vf["sample_id"].n_unique(), vf["VF_gene"].n_unique())
print(sorted(vf["VF_gene"].drop_nulls().unique().to_list()))
print("lookup uniq",lk["Gene_name"].n_unique(),lk.height)
def j(v,l,how="inner"): return v.join(l,left_on="VF_gene",right_on="Gene_name",how=how)
print("inner",j(vf,lk).height, "left",j(vf,lk,"left").height)
print("lk not found",set(lk["Gene_name"])-set(vf["VF_gene"]))
print("vf matched genes",len(set(vf["VF_gene"])&set(lk["Gene_name"])),"of",vf["VF_gene"].n_unique())
print("samples surviving",j(vf,lk)["sample_id"].n_unique())
# case/space
v2=vf.with_columns(pl.col("VF_gene").str.to_uppercase()); print("upper->inner",j(v2,lk).height)
l2=pl.concat([lk,pl.DataFrame({"Gene_name":["iss"],"Location":["x"],"Name_plasmid":["x"],"VirulenceFinder":["x"]})]); print("dup key inner",j(vf,l2).height)
l3=lk.with_columns(pl.col("Gene_name")+" "); print("trailing space",j(vf,l3).height)
