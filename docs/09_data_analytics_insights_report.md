# Data Analytics Insights Report
**Smart City Traffic Intelligence — Part 1 | Westbound I-94, Minneapolis–St Paul**

## 1. Executive summary and data reliability
Historical traffic patterns suggest that time of day should be prioritised when planning congestion management, with weather used as a supplementary indicator. The analysis covers 40,575 observed hours from 2 October 2012 to 30 September 2018, with an average of 3,290.65 vehicles/hour and 8.24°C. Congestion (>5,500 vehicles/hour) occurred in 6,107 hours (15.05%).

SQLite and Power Query independently processed the original 48,204 rows (nine columns). After removing 17 exact duplicates, repeated timestamps were consolidated to one record per hour. Invalid weather readings were treated, ten missing temperatures were interpolated, and anomaly flags were retained. All 40,575 timestamps and 15 non-key columns reconciled between platforms within a numeric tolerance of 0.000001. However, only 77.21% of the expected timeline was observed (11,976 missing hours); 74 temperatures remain missing, and 46 traffic and 78 weather hours are flagged. Missing hours were not treated as zero.

## 2. Annual trends and holiday temperatures (Task 1)
| Year | Observed hours | Observed traffic total |
|---|---:|---:|
| 2012 | 2,103 | 6,785,754 |
| 2013 | 7,294 | 24,139,878 |
| 2014 | 4,501 | 14,718,915 |
| 2015 | 3,593 | 11,706,145 |
| 2016 | 7,838 | 25,032,183 |
| 2017 | 8,713 | 29,420,221 |

Observed traffic totals increased through 2013, declined in 2014–2015 and recovered in 2016–2017. The 2017 total exceeded 2016 by 17.53%; however, coverage also improved. The hourly weighted average rose from 3,193.70 in 2016 to 3,376.59 in 2017, a 5.73% increase. The low 2015 total reflects incomplete coverage rather than necessarily lower demand; 2012 begins in October.

For New Year's Day, 2015 had no observations. Average temperatures rose from −6.06°C (18 hours) in 2016 to −3.06°C (24 hours) in 2017; average traffic increased from 1,832 to 2,128 vehicles/hour. Labor Day temperatures declined from 22.17°C in 2015 to 21.86°C in 2016 and 18.14°C in 2017, while traffic averaged 2,430, 2,152 and 2,395 vehicles/hour, respectively (24 hours each). These limited holiday samples show no consistent temperature–traffic pattern and do not establish causation.

## 3. Statistical and congestion findings (Tasks 2–3)
Traffic volume has a median of 3,427, population standard deviation of 1,984.75, population variance of 3,939,226.41 and a range of 0–7,280 vehicles/hour. This wide dispersion indicates substantial variability in hourly demand. Across 40,501 valid temperature–traffic pairs, Pearson correlation is +0.1394 (R² = 1.94%), indicating a weak positive linear association. Time, season and travel behaviour may confound this relationship.

Using exact Clear weather labels and eligible observations, the probability of Clear weather is 33.00%, and the joint probability of Clear weather and congestion is 4.35%. Among 6,104 congestion hours with eligible weather/temperature, 28.87% were Clear and 27.83% had temperatures above 292 K (18.85°C). Observed joint probability (4.35%) is below that expected under independence (4.97%), indicating a negative empirical association rather than exact independence. Congestion occurred in 13.18% of Clear hours versus 17.17% of Clouds hours; the odds ratio of 0.733 indicates 26.72% lower odds under Clear conditions. Sensitivity checks excluding anomaly or imputation flags preserve this conclusion. These are historical associations, not causal effects.

## 4. Dashboard findings and mobility recommendations (Task 4)
The interactive Power BI dashboard includes daily trends, hourly patterns, weather comparisons, a temperature scatter plot, three KPI cards and hour, weather and traffic-category slicers. The 2017 hourly profile peaks at 16:00 (5,834 vehicles/hour), followed by the morning peak at 07:00 (4,820); the lowest average occurs at 03:00 (386). The 2016 daily minimum of 277 vehicles/hour on 23 July contains 20 flagged hours, illustrating why abnormal observations require review.

Smoke (4,443 vehicles/hour, n=2) and Squall (420, n=1) have the highest and lowest single-condition averages, a difference of 4,023. With at least 100 observations per condition, Haze (3,694) and Mist (2,793) differ by 901 vehicles/hour. Warmer bands from 25°C to below 35°C have elevated average volumes (4,416–4,773); the hottest band has only seven observations. Maximum traffic occurred at −2.4°C, reinforcing that temperature alone is insufficient.

**Recommended actions**
- Prioritise monitoring, staffing and demand-management measures around the morning and afternoon peaks; provide commuters with lower-demand travel-window guidance.
- Incorporate weather into congestion alerts alongside time-of-day, weekday and holiday effects; avoid thresholds based on rare weather categories.
- Monitor missing hours and investigate flagged sensor readings. Display sample sizes and coverage alongside comparisons before making operational decisions.
- Extend these findings into a reproducible Python pipeline and predictive models. Validate on chronological holdouts and assess performance by time and weather group before deployment.

**Evidence:** Metro Interstate Traffic Volume dataset; Part 1 SQLite queries, statistical and probability analysis, and Power BI dashboard documentation (08_powerbi_dashboard.md). Findings describe one corridor and historical observations; they do not measure travel speed, actual accidents or network-wide traffic.
