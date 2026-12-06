# Selective test for a difference in means between two clusters of a
# hierarchical clustering (Gao, Bien and Witten 2024), via clusterpval.
#
# Called by contrasting.rbridge.hier_selective_test:
#   Rscript hier_selective.R in.json out.json
# in.json:  X (n x p, row-major), k, k1, k2, linkage, sig (null = estimate)
# out.json: stat, pval (selective), naive_pval (Wald, ignores the clustering),
#           sig (the sigma both tests used), labels (cutree, numbered from 1)

suppressPackageStartupMessages({
  library(jsonlite)
  library(clusterpval)
})

args <- commandArgs(trailingOnly = TRUE)
inp <- fromJSON(args[[1]])
X <- as.matrix(inp$X)
n <- nrow(X)
p <- ncol(X)

# One sigma for both tests, so they differ only in what they condition on.
# Without a value from the caller, use the pooled within-feature SD around
# the overall mean, which is clusterpval's own isotropic estimate.
sig <- if (is.null(inp$sig)) sqrt(sum(scale(X, scale = FALSE)^2) / (n * p - p)) else inp$sig

link <- inp$linkage
d2 <- dist(X)^2
hcl <- hclust(d2, method = link)
labels <- cutree(hcl, k = inp$k)

res <- test_hier_clusters_exact(
  X, link = link, hcl = hcl, K = inp$k, k1 = inp$k1, k2 = inp$k2,
  iso = TRUE, sig = sig, dist = d2
)

# The naive Wald test treats the two clusters as if fixed in advance:
# ||mean1 - mean2||^2 / (sig^2 (1/n1 + 1/n2)) ~ chi-squared(p).
in1 <- labels == inp$k1
in2 <- labels == inp$k2
diff <- colMeans(X[in1, , drop = FALSE]) - colMeans(X[in2, , drop = FALSE])
wald <- sum(diff^2) / (sig^2 * (1 / sum(in1) + 1 / sum(in2)))
naive <- pchisq(wald, df = p, lower.tail = FALSE)

write_json(
  list(stat = res$stat, pval = res$pval, naive_pval = naive, sig = sig,
       labels = as.integer(labels)),
  args[[2]], auto_unbox = TRUE, digits = NA
)
