# Seed Data

There's no static SQL seed file here -- the synthetic demo dataset is
generated dynamically by [`demo/generator.py`](../../demo/generator.py)
instead, since it needs to produce realistic, internally-consistent
timestamps (spread across the last 7 days, ending "now") and run the
detection + correlation pipeline over the result. See the root README's
Installation section for how to run it.
