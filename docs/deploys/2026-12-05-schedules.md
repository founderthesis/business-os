# 5 Dec: schedule changes (decision 739)

Cron changes only. No stored prompt changed.

- Host boards, trig_01K8bueCr2xsPkbgQzjeRKsz: `CRON_TZ=Asia/Tokyo 15 8 * * *` (was `15 8,12,16,20 * * *`).
- Sarika's editing asks, trig_01SXrnWJb2iz5Q3zts34VZu4: `CRON_TZ=Asia/Kolkata 15 13 * * *` (was `* * 1-6`), so it is the one weekend run, Sat and Sun.
- Sarika's editing asks, trig_0177CBiFc4zP8SGCaVip97Gc: `CRON_TZ=Asia/Kolkata 47 15,22 * * 1-5` (was 1-6).
- Sarika's editing asks, trig_01AU4fQevmq39TDZX6LvC4cq: `CRON_TZ=Asia/Kolkata 17 11,12,18 * * 1-5` (was 1-6).

Each cron was read back from update_trigger's own result. Routines inventory rows and the Change log were updated the same day.
