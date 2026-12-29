# Chicago food inspections

Which kinds of places fail food inspections most often, and is it getting better?

This uses 274,893 Chicago food inspections from January 2010 to December 24, 2026.

## Which places fail most?

**Liquor businesses fail most often, at 37%. Across all places it's 22%, the same as restaurants.**

![Failure rate by type of place](fail_rate_by_type.png)

## Is it getting better?

**Not clearly.** Restaurants failed 24% of all inspections in 2010 and 22% in 2026. Routine visits went the other way, from 19% to 23%. Both have come down since 2022.

![Restaurant failure rate by year](restaurant_fail_rate_by_year.png)

The reason for the visit matters a lot:

| Restaurant visit | Failed |
|---|---|
| New license | 34% |
| Complaint | 34% |
| Routine visit (the city calls it a "canvass") | 22% |
| Re-inspection after a routine visit | 7% |

## Limits

- The city changed its inspection procedures on July 1, 2018, so be careful comparing years before and after.
- A place can be inspected many times. These are shares of inspections, not of businesses.
- The rate depends on which visits happen. The mix of new licenses, complaints and re-inspections differs by type of place and by year.
- The liquor figure comes from only 1,180 inspections. Restaurants have 186,780.
- "Out of Business", "No Entry", "Not Ready" and "Business Not Located" are left out, because no inspection was completed.

## Run it

Download the data (38 MB) into this folder, then run the script:

```bash
curl -gf -o inspections.csv 'https://data.cityofchicago.org/resource/4ijn-s7e5.csv?$select=inspection_id,dba_name,facility_type,risk,zip,inspection_date,inspection_type,results&$limit=400000'
python3 inspections.py
```

It needs pandas and matplotlib. The chart titles and this page describe the December 2026 data, so check them again after a new download.

Data: [Food Inspections, City of Chicago](https://data.cityofchicago.org/d/4ijn-s7e5)
