# Toy checks

`test_toys.py` builds small synthetic recordings. No source rows.

1. Rebuild issues one disagreement pair. Recency hits, resemblance
   misses.
2. An early return is not skipped in favour of a later in-window start.
3. One added start can complete a one-return forecast.
4. One added start can sit in two overlapping 12 s horizons.
5. An added start can enter a later 30 s history and change B/C.
6. An added start that shares an existing time is rejected.
7. Two added starts, one in each of two other recordings, can reverse a
   toy lead while keeping the observed paired order.
8. When only one unresolved disagreement case is available, one addition
   cannot erase a lead of 2.

These toys show the rules. They are not the table certificate.
