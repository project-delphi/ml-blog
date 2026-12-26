# Per-feature tests after k-means (Chen and Gao 2025), via CADET.
#
# Called by contrasting.rbridge.kmeans_feature_tests:
#   Rscript kmeans_1f.R in.json out.json
# in.json:  reps (list of n x q matrices), k, cluster_1, cluster_2, sig, seed
# out.json: one record per replicate: clusters (k-means labels, numbered from 1),
#           p_naive and p_selective (one per feature), test_stat (CADET's test statistic
#           per feature).
#
# CADET reruns its own k-means (Lloyd's algorithm from `seed`) inside every
# call, and the selective p-value conditions on that run, so every number
# returned refers to one and the same clustering of each replicate.

suppressPackageStartupMessages({
  library(jsonlite)
  library(CADET)
})

args <- commandArgs(trailingOnly = TRUE)
inp <- fromJSON(args[[1]], simplifyMatrix = TRUE)

run_one <- function(X) {
  X <- as.matrix(X)
  out <- lapply(seq_len(ncol(X)), function(j) {
    kmeans_inference_1f(
      X, k = inp$k, cluster_1 = inp$cluster_1, cluster_2 = inp$cluster_2,
      feat = j, iso = TRUE, sig = inp$sig, iter.max = 20, seed = inp$seed
    )
  })
  list(
    clusters = as.integer(out[[1]]$final_cluster),
    p_naive = sapply(out, `[[`, "p_naive"),
    p_selective = sapply(out, `[[`, "pval"),
    test_stat = sapply(out, function(r) as.numeric(r$test_stat))
  )
}

reps <- inp$reps
if (is.array(reps) && length(dim(reps)) == 3) {
  reps <- lapply(seq_len(dim(reps)[1]), function(i) reps[i, , ])
}
write_json(lapply(reps, run_one), args[[2]], auto_unbox = FALSE, digits = NA)
