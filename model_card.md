# Model card: City Hotel cancellation model

| Field | |
|---|---|
| **Decision and user** | The City Hotel revenue manager, for each new booking: resell the room if it's likely to cancel, otherwise hold it. |
| **Unit of prediction** | One City Hotel booking. |
| **Target** | `is_canceled`: 1 = cancelled or no-show, 0 = checked in. Resort Hotel bookings are excluded. |
| **Data** | Hotel Booking Demand (Antonio, de Almeida & Nunes, 2019; CC BY 4.0). Real booking records, not synthetic. 79,162 City Hotel bookings after cleaning, arrivals July 2015 – August 2017, 41.79% cancelled. See `data.md`. |
| **Features** | Known at prediction time? yes for all 19: `lead_time`, `arrival_month`, `arrival_weekday`, `stays_in_weekend_nights`, `stays_in_week_nights`, `adults`, `children`, `babies`, `meal`, `market_segment`, `distribution_channel`, `customer_type`, `reserved_room_type`, `deposit_type`, `is_repeated_guest`, `previous_cancellations`, `previous_bookings_not_canceled`, `adr`, `days_in_waiting_list`. |
| **Excluded on purpose** | Leakage (recorded after booking): `country`, `total_of_special_requests`, `booking_changes`, `required_car_parking_spaces`, `assigned_room_type`, `reservation_status`, `reservation_status_date`. IDs: `agent`, `company`. Unavailable in use: `arrival_date_year` (future years aren't in training). Not needed: `hotel` (constant), `arrival_date_week_number`, `arrival_date_day_of_month`, `arrival_date_month` (replaced by `arrival_month` and `arrival_weekday`). Changed from my checkpoint: `country` was "yes", but it's confirmed at check-in, so it's leakage (AUC 0.799 → 0.846 with it). `deposit_type` was "no", but it's set at booking, so I use it. |
| **Split** | Time split. Train: arrivals before 1 April 2017 (60,060 rows, 41.11% cancelled). Test: 1 April – 31 August 2017 (19,102 rows, 43.92% cancelled). The model will be used on future bookings, and a random split scored AUC 0.880 vs 0.799, so it would flatter the model. |
| **Baseline** | "Resell if `deposit_type` is Non Refund", the cheapest simple rule on train. Test cost €1,781,408 vs €1,648,611 for my model. Holding every room costs €2,609,290. |
| **Model** | HistGradientBoostingClassifier in a Pipeline with one-hot encoding, `random_state=42`. Test AUC 0.799, accuracy 72.2%, cost €1,648,611. Logistic regression: AUC 0.779, cost €1,705,213. |
| **Threshold and cost** | €311 per missed cancellation and €311 per walked guest (a comparable room elsewhere for their stay). €311 is the average adr × nights of checked-in City Hotel bookings (€311.38, before cleaning). Threshold 0.50. My checkpoint used €105, but that was one night against a full stay; at €105 the threshold would be 0.25 and the model would resell about 70% of bookings. |
| **Where it is weakest** | Online TA: 38.4% error rate, and 58.9% of test bookings. |
| **Do not use it for** | Reselling rooms automatically without a person reviewing (especially Online TA), the Resort Hotel, or pricing. |
| **What would change the recommendation** | In the 0.30–0.70 table (0.05 steps), 0.50 is cheapest while a walked guest costs about €265–€388. Above €388, use 0.55; below €265, use 0.45. Also if the model stops beating the Non Refund rule on newer bookings. |
