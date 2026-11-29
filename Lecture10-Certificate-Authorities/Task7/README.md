# Task 7: is this validity allowed?

![A time line of the limits: 825 days from 1 March 2018, 398 days from 1 September 2020, 200 days from 15 March 2026, 100 days from 15 March 2027, 47 days from 15 March 2029. For each of the 8 certificates in certs/: is the number of days valid within the limit on the day it was issued?](figure.svg)

Check the 8 certificates in `certs/` against the limit in force on the day each was issued. `coventry.pem` and `python-org.pem` are real; the other six were made for this task, some dated in the future.

| Issued on or after | At most |
|---|---|
| 1 March 2018 | 825 days |
| 1 September 2020 | 398 days |
| 15 March 2026 | 200 days |
| 15 March 2027 | 100 days |
| 15 March 2029 | 47 days |

## The library calls you need, and `datetime`

```python
cert.not_valid_before                               # 2026-10-13 02:29:16 for coventry.pem: notBefore, in UTC
                                                    # (cryptography 41 gives it without a time zone)
datetime.datetime(2026, 3, 15)                      # 15 March 2026, 00:00, also without a time zone
cert.not_valid_before >= datetime.datetime(2026, 3, 15)
                                                    # True: dates compare with >= like numbers
```

`days` is ready in the starter: `validity_days(cert)` from `cert_ready.py` counts the days as the Baseline Requirements do (both `notBefore` and `notAfter` count, a started day counts as a whole day).

## Steps

In `check_validity.py`, replace the `None`s. Loading each certificate, `days` and the printing are ready.

1. In `max_days(issued)`, return the limit from the table: a chain of `if` statements, the newest date first, and `None` before 1 March 2018. The first line of output checks it for 1 April 2026: it should print 200.
2. `limit`: `max_days` for the issue date of `cert` (its `not_valid_before`). `allowed`: `days <= limit`.
3. `python-org.pem` runs from 13 January 2026 13:03:46 to 14 February 2027 13:03:45; `mail-2027.pem` from 1 April 2027 09:00:00 to 10 July 2027 09:00:00, exactly 100 times 24 hours. Why is the first one OK and the second one TOO LONG?

<details>
<summary>Check your answer</summary>

```
limit for a certificate issued on 1 April 2026: 200
coventry.pem    2026-10-13   91 days, limit 200 : OK
python-org.pem  2026-01-13  397 days, limit 398 : OK
shop-2019.pem   2019-05-01  731 days, limit 825 : OK
shop-2021.pem   2021-03-01  731 days, limit 398 : TOO LONG
api-2026.pem    2026-04-01  398 days, limit 200 : TOO LONG
blog-2026.pem   2026-11-01  200 days, limit 200 : OK
mail-2027.pem   2027-04-01  101 days, limit 100 : TOO LONG
vpn-2029.pem    2029-06-01   91 days, limit  47 : TOO LONG
```

- `python-org.pem` lives exactly 397 days and was issued in January 2026, before the limit dropped to 200 days: OK. The same validity issued in April 2026 (`api-2026.pem`) is too long.
- `mail-2027.pem`: 100 times 24 hours plus the last second is more than 100 days: too long.
- Coventry counts as 91 days: it is almost one hour longer than 90 days. Task 5 showed 90 because it rounded the difference; the CA/Browser Forum counts both ends (one second is added) and every started day as a whole day, so the extra hour makes day 91. In 2029 even 90 days will be too long.

</details>

## Run

With cryptography 41 or newer:

```
pip install cryptography
python3 check_validity.py
```
