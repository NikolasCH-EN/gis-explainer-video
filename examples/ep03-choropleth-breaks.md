# Episode 3 — Same data, opposite map

Hook: two choropleths side by side, one red one calm. "SAME DATA."
Reveal: class breaks slider drags; counties flip color live.
Mechanism: Jenks vs quantile vs equal interval — breaks are an argument,
not a default. Natural breaks are not comparable across years.
Decision: quantile for ranking, equal interval for honest spread,
fixed breaks for any time series. Always show the histogram.
Verdict: "Who chose your breaks — you, or the default button?"
