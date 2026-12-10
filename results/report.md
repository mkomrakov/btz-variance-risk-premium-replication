# Replication results

Monthly sample from 1990-01 through 2007-12. Return series: total.

## Table 1. Summary statistics

| variable | mean | std dev | skewness | kurtosis | ar1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| excess_return | 5.919 | 47.657 | -0.637 | 4.252 | -0.033 |
| vrp | 18.301 | 15.132 | 2.144 | 12.062 | 0.494 |
| iv | 33.229 | 23.734 | 2.015 | 9.115 | 0.787 |
| rv | 14.928 | 15.246 | 2.723 | 12.980 | 0.702 |
| log_pe | 3.110 | 0.266 | 0.564 | 2.745 | 0.980 |
| log_pd | 3.937 | 0.329 | -0.256 | 1.969 | 0.986 |
| default_spread | 0.840 | 0.205 | 0.898 | 3.284 | 0.943 |
| term_spread | 1.687 | 1.186 | 0.094 | 1.787 | 0.978 |
| relative_rate | -0.100 | 0.755 | -0.354 | 2.834 | 0.785 |
| cay | 1.075 | 1.721 | -0.288 | 1.785 | 0.976 |

### Correlation matrix

| variable | excess return | vrp | iv | rv | log pe | log pd | default spread | term spread | relative rate | cay |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| excess_return | 1.000 | -0.304 | -0.339 | -0.226 | -0.036 | 0.006 | -0.059 | -0.011 | 0.044 | 0.103 |
| vrp | -0.304 | 1.000 | 0.779 | 0.221 | 0.236 | 0.066 | 0.097 | -0.084 | -0.254 | 0.199 |
| iv | -0.339 | 0.779 | 1.000 | 0.783 | 0.453 | 0.312 | 0.263 | -0.143 | -0.231 | 0.020 |
| rv | -0.226 | 0.221 | 0.783 | 1.000 | 0.470 | 0.420 | 0.314 | -0.140 | -0.108 | -0.167 |
| log_pe | -0.036 | 0.236 | 0.453 | 0.470 | 1.000 | 0.617 | 0.282 | 0.226 | -0.437 | -0.187 |
| log_pd | 0.006 | 0.066 | 0.312 | 0.420 | 0.617 | 1.000 | -0.035 | -0.384 | 0.111 | -0.498 |
| default_spread | -0.059 | 0.097 | 0.263 | 0.314 | 0.282 | -0.035 | 1.000 | 0.210 | -0.391 | -0.313 |
| term_spread | -0.011 | -0.084 | -0.143 | -0.140 | 0.226 | -0.384 | 0.210 | 1.000 | -0.360 | 0.081 |
| relative_rate | 0.044 | -0.254 | -0.231 | -0.108 | -0.437 | 0.111 | -0.391 | -0.360 | 1.000 | -0.140 |
| cay | 0.103 | 0.199 | 0.020 | -0.167 | -0.187 | -0.498 | -0.313 | 0.081 | -0.140 | 1.000 |

### Check against the published variance moments

| variable | mean | std dev | skewness | kurtosis | ar1 | paper mean | paper std dev | paper skewness | paper kurtosis | paper ar1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| vrp | 18.301 | 15.132 | 2.144 | 12.062 | 0.494 | 18.300 | 15.130 | 2.140 | 12.060 | 0.490 |
| iv | 33.229 | 23.734 | 2.015 | 9.115 | 0.787 | 33.230 | 23.730 | 2.020 | 9.110 | 0.790 |
| rv | 14.928 | 15.246 | 2.723 | 12.980 | 0.702 | 14.930 | 15.250 | 2.720 | 12.980 | 0.700 |

## Table 2. Variance risk premium regressions

The t-statistics use the Hodrick covariance estimate. Adjusted R² is in percent.

| horizon months | n | vrp coefficient | paper vrp coefficient | vrp t | paper vrp t | adj r2 pct | paper adj r2 pct |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 215 | 0.383 | 0.390 | 1.444 | 1.760 | 1.045 | 1.070 |
| 3 | 213 | 0.475 | 0.470 | 2.569 | 2.860 | 6.896 | 6.820 |
| 6 | 210 | 0.300 | 0.300 | 2.041 | 2.150 | 5.641 | 5.420 |
| 9 | 207 | 0.176 | 0.170 | 1.326 | 1.360 | 2.575 | 2.300 |
| 12 | 204 | 0.132 | 0.120 | 0.998 | 1.000 | 1.550 | 1.230 |
| 15 | 201 | 0.119 | 0.110 | 0.964 | 0.940 | 1.401 | 1.000 |
| 18 | 198 | 0.075 | 0.060 | 0.632 | 0.560 | 0.347 | 0.050 |
| 24 | 192 | 0.027 | 0.010 | 0.251 | 0.110 | -0.398 | -0.500 |

## Table 3. Monthly return regressions

| horizon months | model | term | coefficient | hodrick t | adj r2 pct |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | vrp | intercept | -0.634 | -0.132 | 1.045 |
| 1 | vrp | vrp | 0.383 | 1.444 | 1.045 |
| 1 | iv | intercept | -0.331 | -0.062 | 0.566 |
| 1 | iv | iv | 0.202 | 1.131 | 0.566 |
| 1 | rv | intercept | 4.703 | 1.147 | -0.338 |
| 1 | rv | rv | 0.112 | 0.411 | -0.338 |
| 1 | log_pe | intercept | 111.526 | 2.719 | 3.186 |
| 1 | log_pe | log_pe | -2.817 | -2.494 | 3.186 |
| 1 | log_pd | intercept | 78.851 | 1.896 | 1.184 |
| 1 | log_pd | log_pd | -1.534 | -1.714 | 1.184 |
| 1 | default_spread | intercept | 13.988 | 0.897 | -0.315 |
| 1 | default_spread | default_spread | -0.757 | -0.489 | -0.315 |
| 1 | term_spread | intercept | 7.596 | 1.301 | -0.436 |
| 1 | term_spread | term_spread | -0.726 | -0.280 | -0.436 |
| 1 | relative_rate | intercept | 6.578 | 2.062 | -0.347 |
| 1 | relative_rate | relative_rate | 2.200 | 0.544 | -0.347 |
| 1 | cay | intercept | 3.233 | 0.935 | 0.634 |
| 1 | cay | cay | 2.888 | 1.881 | 0.634 |
| 1 | vrp_pe | intercept | 124.538 | 2.991 | 5.741 |
| 1 | vrp_pe | vrp | 0.554 | 2.020 | 5.741 |
| 1 | vrp_pe | log_pe | -3.438 | -2.938 | 5.741 |
| 1 | vrp_cay | intercept | -2.173 | -0.464 | 1.253 |
| 1 | vrp_cay | vrp | 0.331 | 1.200 | 1.253 |
| 1 | vrp_cay | cay | 2.299 | 1.410 | 1.253 |
| 1 | pe_cay | intercept | 101.983 | 2.518 | 3.226 |
| 1 | pe_cay | log_pe | -2.619 | -2.341 | 3.226 |
| 1 | pe_cay | cay | 1.969 | 1.329 | 3.226 |
| 1 | vrp_pe_cay | intercept | 120.261 | 2.893 | 5.366 |
| 1 | vrp_pe_cay | vrp | 0.532 | 1.842 | 5.366 |
| 1 | vrp_pe_cay | log_pe | -3.334 | -2.841 | 5.366 |
| 1 | vrp_pe_cay | cay | 0.772 | 0.483 | 5.366 |
| 1 | vrp_pe_rates | intercept | 130.193 | 2.789 | 5.116 |
| 1 | vrp_pe_rates | vrp | 0.572 | 2.000 | 5.116 |
| 1 | vrp_pe_rates | log_pe | -3.689 | -2.780 | 5.116 |
| 1 | vrp_pe_rates | term_spread | 1.984 | 0.701 | 5.116 |
| 1 | vrp_pe_rates | relative_rate | -0.634 | -0.131 | 5.116 |

## Table 4. Quarterly return regressions

| horizon months | model | term | coefficient | hodrick t | adj r2 pct |
| ---: | --- | --- | ---: | ---: | ---: |
| 3 | vrp | intercept | -2.231 | -0.573 | 6.896 |
| 3 | vrp | vrp | 0.475 | 2.569 | 6.896 |
| 3 | iv | intercept | 0.057 | 0.012 | 2.558 |
| 3 | iv | iv | 0.194 | 1.304 | 2.558 |
| 3 | rv | intercept | 6.442 | 1.554 | -0.474 |
| 3 | rv | rv | 0.003 | 0.012 | -0.474 |
| 3 | log_pe | intercept | 103.432 | 2.495 | 9.380 |
| 3 | log_pe | log_pe | -2.597 | -2.276 | 9.380 |
| 3 | log_pd | intercept | 75.624 | 1.822 | 4.301 |
| 3 | log_pd | log_pd | -1.464 | -1.636 | 4.301 |
| 3 | default_spread | intercept | 20.182 | 1.287 | 1.111 |
| 3 | default_spread | default_spread | -1.362 | -0.871 | 1.111 |
| 3 | term_spread | intercept | 7.320 | 1.228 | -0.426 |
| 3 | term_spread | term_spread | -0.489 | -0.185 | -0.426 |
| 3 | relative_rate | intercept | 6.788 | 2.121 | 0.442 |
| 3 | relative_rate | relative_rate | 3.383 | 0.914 | 0.442 |
| 3 | cay | intercept | 3.398 | 0.959 | 2.721 |
| 3 | cay | cay | 2.786 | 1.795 | 2.721 |
| 3 | vrp_pe | intercept | 118.266 | 2.797 | 21.637 |
| 3 | vrp_pe | vrp | 0.640 | 3.309 | 21.637 |
| 3 | vrp_pe | log_pe | -3.309 | -2.791 | 21.637 |
| 3 | vrp_cay | intercept | -3.667 | -0.910 | 8.099 |
| 3 | vrp_cay | vrp | 0.430 | 2.286 | 8.099 |
| 3 | vrp_cay | cay | 2.035 | 1.288 | 8.099 |
| 3 | pe_cay | intercept | 93.985 | 2.312 | 10.403 |
| 3 | pe_cay | log_pe | -2.400 | -2.135 | 10.403 |
| 3 | pe_cay | cay | 1.911 | 1.291 | 10.403 |
| 3 | vrp_pe_cay | intercept | 115.387 | 2.767 | 21.361 |
| 3 | vrp_pe_cay | vrp | 0.625 | 3.191 | 21.361 |
| 3 | vrp_pe_cay | log_pe | -3.240 | -2.766 | 21.361 |
| 3 | vrp_pe_cay | cay | 0.513 | 0.345 | 21.361 |
| 3 | vrp_pe_rates | intercept | 114.631 | 2.446 | 22.284 |
| 3 | vrp_pe_rates | vrp | 0.692 | 3.517 | 22.284 |
| 3 | vrp_pe_rates | log_pe | -3.363 | -2.550 | 22.284 |
| 3 | vrp_pe_rates | term_spread | 2.890 | 1.027 | 22.284 |
| 3 | vrp_pe_rates | relative_rate | 2.352 | 0.533 | 22.284 |

## Table 5. Annual return regressions

| horizon months | model | term | coefficient | hodrick t | adj r2 pct |
| ---: | --- | --- | ---: | ---: | ---: |
| 12 | vrp | intercept | 4.388 | 1.353 | 1.550 |
| 12 | vrp | vrp | 0.132 | 0.998 | 1.550 |
| 12 | iv | intercept | 7.270 | 2.202 | -0.450 |
| 12 | iv | iv | -0.012 | -0.121 | -0.450 |
| 12 | rv | intercept | 9.249 | 3.015 | 2.600 |
| 12 | rv | rv | -0.162 | -0.942 | 2.600 |
| 12 | log_pe | intercept | 94.329 | 2.290 | 28.042 |
| 12 | log_pe | log_pe | -2.336 | -2.057 | 28.042 |
| 12 | log_pd | intercept | 80.166 | 2.104 | 19.358 |
| 12 | log_pd | log_pd | -1.554 | -1.859 | 19.358 |
| 12 | default_spread | intercept | 14.664 | 1.064 | 1.418 |
| 12 | default_spread | default_spread | -0.780 | -0.577 | 1.418 |
| 12 | term_spread | intercept | 5.586 | 0.894 | -0.148 |
| 12 | term_spread | term_spread | 0.716 | 0.275 | -0.148 |
| 12 | relative_rate | intercept | 7.228 | 2.270 | 4.658 |
| 12 | relative_rate | relative_rate | 4.197 | 1.169 | 4.658 |
| 12 | cay | intercept | 3.705 | 1.005 | 8.214 |
| 12 | cay | cay | 2.551 | 1.606 | 8.214 |
| 12 | vrp_pe | intercept | 99.561 | 2.414 | 34.903 |
| 12 | vrp_pe | vrp | 0.253 | 2.012 | 34.903 |
| 12 | vrp_pe | log_pe | -2.602 | -2.282 | 34.903 |
| 12 | vrp_cay | intercept | 2.232 | 0.619 | 8.647 |
| 12 | vrp_cay | vrp | 0.088 | 0.661 | 8.647 |
| 12 | vrp_cay | cay | 2.411 | 1.502 | 8.647 |
| 12 | pe_cay | intercept | 85.401 | 2.046 | 30.020 |
| 12 | pe_cay | log_pe | -2.142 | -1.868 | 30.020 |
| 12 | pe_cay | cay | 1.372 | 0.883 | 30.020 |
| 12 | vrp_pe_cay | intercept | 93.748 | 2.252 | 35.374 |
| 12 | vrp_pe_cay | vrp | 0.232 | 1.938 | 35.374 |
| 12 | vrp_pe_cay | log_pe | -2.463 | -2.149 | 35.374 |
| 12 | vrp_pe_cay | cay | 0.825 | 0.540 | 35.374 |
| 12 | vrp_pe_rates | intercept | 91.929 | 2.073 | 40.325 |
| 12 | vrp_pe_rates | vrp | 0.322 | 2.614 | 40.325 |
| 12 | vrp_pe_rates | log_pe | -2.582 | -2.082 | 40.325 |
| 12 | vrp_pe_rates | term_spread | 3.311 | 1.230 | 40.325 |
| 12 | vrp_pe_rates | relative_rate | 2.897 | 0.785 | 40.325 |

## Table 6. Risk-return regressions

| horizon months | model | term | coefficient | hodrick t | adj r2 pct |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | rv_vrp | intercept | -0.953 | -0.178 | 0.587 |
| 1 | rv_vrp | rv | 0.029 | 0.108 | 0.587 |
| 1 | rv_vrp | vrp | 0.376 | 1.416 | 0.587 |
| 1 | rv_vrp_pe | intercept | 153.020 | 3.426 | 6.796 |
| 1 | rv_vrp_pe | rv | 0.430 | 1.431 | 6.796 |
| 1 | rv_vrp_pe | vrp | 0.504 | 1.851 | 6.796 |
| 1 | rv_vrp_pe | log_pe | -4.348 | -3.381 | 6.796 |
| 1 | rv_vrp_pe_rates | intercept | 169.983 | 3.379 | 6.721 |
| 1 | rv_vrp_pe_rates | rv | 0.523 | 1.638 | 6.721 |
| 1 | rv_vrp_pe_rates | vrp | 0.523 | 1.849 | 6.721 |
| 1 | rv_vrp_pe_rates | log_pe | -5.010 | -3.350 | 6.721 |
| 1 | rv_vrp_pe_rates | term_spread | 3.505 | 1.130 | 6.721 |
| 1 | rv_vrp_pe_rates | relative_rate | -1.362 | -0.286 | 6.721 |
| 3 | rv_vrp | intercept | -1.064 | -0.240 | 6.833 |
| 3 | rv_vrp | rv | -0.110 | -0.395 | 6.833 |
| 3 | rv_vrp | vrp | 0.500 | 2.640 | 6.833 |
| 3 | rv_vrp_pe | intercept | 134.827 | 3.088 | 22.829 |
| 3 | rv_vrp_pe | rv | 0.249 | 0.841 | 22.829 |
| 3 | rv_vrp_pe | vrp | 0.609 | 3.128 | 22.829 |
| 3 | rv_vrp_pe | log_pe | -3.836 | -3.081 | 22.829 |
| 3 | rv_vrp_pe_rates | intercept | 139.417 | 2.817 | 24.337 |
| 3 | rv_vrp_pe_rates | rv | 0.321 | 1.001 | 24.337 |
| 3 | rv_vrp_pe_rates | vrp | 0.659 | 3.345 | 24.337 |
| 3 | rv_vrp_pe_rates | log_pe | -4.180 | -2.874 | 24.337 |
| 3 | rv_vrp_pe_rates | term_spread | 3.781 | 1.214 | 24.337 |
| 3 | rv_vrp_pe_rates | relative_rate | 1.817 | 0.417 | 24.337 |
| 12 | rv_vrp | intercept | 6.503 | 1.985 | 5.769 |
| 12 | rv_vrp | rv | -0.205 | -1.190 | 5.769 |
| 12 | rv_vrp | vrp | 0.181 | 1.393 | 5.769 |
| 12 | rv_vrp_pe | intercept | 103.652 | 2.615 | 34.890 |
| 12 | rv_vrp_pe | rv | 0.059 | 0.453 | 34.890 |
| 12 | rv_vrp_pe | vrp | 0.245 | 1.896 | 34.890 |
| 12 | rv_vrp_pe | log_pe | -2.730 | -2.507 | 34.890 |
| 12 | rv_vrp_pe_rates | intercept | 100.918 | 2.338 | 41.111 |
| 12 | rv_vrp_pe_rates | rv | 0.114 | 0.878 | 41.111 |
| 12 | rv_vrp_pe_rates | vrp | 0.308 | 2.433 | 41.111 |
| 12 | rv_vrp_pe_rates | log_pe | -2.875 | -2.377 | 41.111 |
| 12 | rv_vrp_pe_rates | term_spread | 3.612 | 1.315 | 41.111 |
| 12 | rv_vrp_pe_rates | relative_rate | 2.683 | 0.724 | 41.111 |

## Other variance measures at three months

| horizon months | model | term | coefficient | hodrick t | adj r2 pct |
| ---: | --- | --- | ---: | ---: | ---: |
| 3 | volatility_spread | intercept | -7.776 | -1.351 | 6.545 |
| 3 | volatility_spread | volatility_spread | 7.290 | 2.628 | 6.545 |
| 3 | vrp_daily_rv | intercept | 1.252 | 0.336 | 4.508 |
| 3 | vrp_daily_rv | vrp_daily_rv | 0.420 | 2.218 | 4.508 |
