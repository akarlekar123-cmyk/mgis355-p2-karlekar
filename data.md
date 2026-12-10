# Data

## Source
Hotel Booking Demand, Antonio, de Almeida & Nunes, *Data in Brief* 22 (2019), https://www.sciencedirect.com/science/article/pii/S2352340918315191. License: CC BY 4.0 (article and data).

I downloaded `hotels.csv` from TidyTuesday (2020-02-11): https://github.com/rfordatascience/tidytuesday/blob/main/data/2020/2020-02-11/readme.md. TidyTuesday combined the paper's two files, H1 (Resort Hotel) and H2 (City Hotel), and added the `hotel` column. 

## Rows and columns
- 119,390 rows × 32 columns.
- I used the 79,330 City Hotel rows; 79,162 after cleaning.
- Arrivals July 2015 – August 2017.

## Problems I found and what I did
1. **25,902 exact duplicate rows**, mostly group bookings (one row per room). I kept them. Dropping them would cut the cancel rate from 41.8% to 30.1%, which isn't the real hotel. 25,889 remain after cleaning.
2. **167 bookings with zero guests.** Dropped.
3. **`agent` and `company` are ID numbers stored as floats.** Not used as features.
4. **One booking with adr = €5,400** (next highest is €510). Dropped.
5. **Two training bookings with 9 and 10 babies** (probably typos). Kept, but the app only allows 0–2 babies.
6. **1,208 bookings with adr = €0:** 508 Complementary, 331 zero-night stays (23 are both), 392 unexplained. 137 had zero guests and were dropped in item 2. I kept the other 1,071 and list them as a limitation.
7. **`children` had 4 nulls.** Filled with 0.
