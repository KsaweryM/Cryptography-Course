# Task 9: is this validity allowed?

![A time line of the limits: 825 days from 1 March 2018, 398 days from 1 September 2020, 200 days from 15 March 2026, 100 days from 15 March 2027, 47 days from 15 March 2029. For each of the 8 certificates in certs/: is the number of days valid within the limit on the day it was issued?](figure.svg)

Check the 8 certificates in `certs/` against the limit in force on the day each was issued. `coventry.pem` and `python-org.pem` are real; the other six were made for this task, some dated in the future.

| Issued on or after | At most |
|---|---|
| 1 March 2018 | 825 days |
| 1 September 2020 | 398 days |
| 15 March 2026 | 200 days |
| 15 March 2027 | 100 days |
| 15 March 2029 | 47 days |

## Steps

Open `check_validity.py` next to this README. You fill in the `None`s; everything else is ready. Run the file after every step.

**Step 1. Read what is ready.** First look at the two dates of one certificate with the tool of Task 1:

```
python3 ../simpleSSL/simpleSSL.py x509 -in certs/coventry.pem -dates
```

```
notBefore=Oct 13 02:29:16 2026 GMT
notAfter=Jan 11 03:29:14 2027 GMT
```

The starter loads each certificate and counts how many days it is valid:

```python
days = validity_days(cert)      # ready, from cert_ready.py
```

`validity_days` counts as the rules of the CA/Browser Forum do: from `notBefore` to `notAfter`, both ends included, and a started day counts as a whole day. Run the file: every certificate says `not done yet`.

**Step 2. The limit for a date: `max_days(issued)`.** Write the table above as `if` statements, the **newest** date first: the first rule that fits gives the answer. Dates compare with `>=` like numbers. The first two rules:

```python
if issued >= datetime.datetime(2029, 3, 15):
    return 47
if issued >= datetime.datetime(2027, 3, 15):
    return 100
```

Add the other three rules the same way, and at the end `return None` (no limit before 1 March 2018). Run the file: the first line says `limit for a certificate issued on 1 April 2026: 200`.

**Step 3. Is the certificate allowed: `limit` and `allowed`.** The limit is the one on the day the certificate was issued, its `notBefore`:

```python
limit = max_days(cert.not_valid_before)
allowed = days <= limit
```

Run the file: every certificate gets `OK` or `TOO LONG`.

**Step 4. Think.**
- `python-org.pem` and `api-2026.pem` both live almost 400 days. Why is one OK and the other TOO LONG?
- `mail-2027.pem` runs from 1 April 2027 09:00:00 to 10 July 2027 09:00:00, exactly 100 times 24 hours. Why is it TOO LONG?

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
- Coventry counts as 91 days: it is almost one hour longer than 90 days. Task 4 showed 90 because it rounded the difference; the CA/Browser Forum counts both ends (one second is added) and every started day as a whole day, so the extra hour makes day 91. In 2029 even 90 days will be too long.

</details>

## Run

With cryptography 41 or newer, in a terminal opened in this folder:

```
pip install cryptography
python3 check_validity.py
```
