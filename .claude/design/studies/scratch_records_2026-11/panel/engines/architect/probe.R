pk <- c("arrow","ggplot2","dplyr","jsonlite","svglite","ragg")
print(sapply(pk, requireNamespace, quietly=TRUE))
print(R.version.string)
