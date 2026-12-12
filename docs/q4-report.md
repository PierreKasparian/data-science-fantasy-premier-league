# Q4 — Which cheap players play like an expensive star?

## Method

**Data and cut-off.** We used the shared 2017/18 FPL table from the foundation workflow and the Wyscout match events, joined at player level. The analysis stops at FPL gameweek 19 (matches on or before 24 December 2017, 190 fixtures), leaving gameweeks 20–38 for evaluation. We kept outfield players with at least 900 FPL minutes up to the cut-off: 191 players (84 defenders, 82 midfielders, 25 forwards). Per-90 rates use FPL minutes up to the cut-off. A player counts as _cheap_ if his FPL price is below £5.0m for defenders and below £6.0m for midfielders and forwards. Defenders are much cheaper in FPL, so we used a lower line for them. Goalkeepers were left out: our style features (shots, passes, duels, interceptions and clearances) say little about a keeper's main job of stopping shots, and with only one regular keeper per team there are too few of them to group.

**Features.** Each player is described by eight style features: shots per 90, key passes per 90, passes per 90, pass accuracy, duels per 90, duel success rate, interceptions per 90 and clearances per 90. The per-90 variables and the two rates were z-scored within position before modelling, so that no position or measurement scale dominates the distance. Goals, assists, shots on target and yellow cards per 90 were kept only for describing the clusters; they are not used to cluster or to match players.

**Clustering.** We fitted a separate k-means model for each position on the eight z-scored features, because the same profile means different things in each role. The number of clusters was chosen with the silhouette coefficient: five for defenders, two for midfielders and three for forwards. Each cluster was given a readable name from its centroid profile (for example "ball-playing possession defender"). Clustering is used for interpretation only; it is not used in the look-alike matching.

**Look-alike matching.** For each position we defined the _expensive stars_ as the top 20% most expensive players at the cut-off: 16 defenders, 16 midfielders and 5 forwards. We then compared every star with every cheap player in the same position, computed the Euclidean distance between them on the eight z-scored features, and kept the three closest cheap players (never the player himself). The output is therefore a table star → three cheap look-alikes, with the distance of each match.

**Evaluation.** We checked whether the recommended cheap players did well after the cut-off. For each position we compared three groups on points per 90 in gameweeks 20–38: (i) the unique cheap look-alikes, (ii) an in-form baseline of the same size (the cheap players with the most FPL points before the cut-off), and (iii) all other cheap players. Only players with at least 450 minutes after the cut-off enter the comparison, to avoid noise from cameos. We report means and medians; the comparison is descriptive.

## Results

The clustering found distinct styles in every position. Among defenders, the five clusters separate low-involvement, low-accuracy players (11), duel-heavy but low-success players (15), attacking chance-creating defenders (9), ball-playing possession defenders (16) and clearance-and-interception defenders (33). Midfielders split into a deep-lying ball-retaining group (35) and an advanced attacking group (47). Forwards split into high-volume shooters (8), defensively active low-link-up forwards (4) and duel-heavy low-link-up forwards (13).

The look-alike table is easy to read. In defence, Valencia's closest cheap matches are Mariappa, Gomez and Yedlin. In midfield, Sané and Alli are both matched with Ibe and Gray. Up front, Lukaku maps to Abraham, Morata to Abraham, Murray and Pérez, and Kane to Joselu, Abraham and Rodriguez. The cheap players repeat the star's shooting, passing or defensive profile rather than his price or reputation.

The evaluation after the cut-off points in the same direction. In all three positions, look-alikes average more points per 90 than both comparison groups, between 12% and 19% above the in-form baseline (table). The medians tell the same story.

| Position | In-form baseline | Model look-alikes | Other cheap players | Difference vs baseline |
| -------- | ---------------- | ----------------- | ------------------- | ---------------------- |
| DEF      | 2.64             | 3.15              | 2.58                | +0.50 (+19%)           |
| MID      | 3.22             | 3.61              | 3.03                | +0.39 (+12%)           |
| FWD      | 3.82             | 4.45              | 3.89                | +0.63 (+16%)           |

The effect is consistent but should not be over-read. The samples are small, especially in attack (5 look-alikes with enough minutes after the cut-off, 5 baseline players, 3 other cheap players), and we did not test significance. The result is best read as evidence that a style-based shortlist is more useful than simply picking cheap players in form, not as a guarantee that these players will keep scoring. The two groups also overlap: about 40% of the look-alikes (15 of 35) are also in the in-form baseline, so part of the gap comes from the players that differ.

The practical output is the star → three cheap look-alikes table, with cluster profiles and PCA plots as supporting views. Together they show how cheap players map onto the styles of the most expensive players in their position, and turn the shortlist into something a fantasy manager can use: pick a star whose style you want, then take the closest cheap player who is likely to get minutes. An interactive KNIME view brings these together: choose a position, see the PCA map with the cheap players highlighted, and read the star → look-alike table below it.
