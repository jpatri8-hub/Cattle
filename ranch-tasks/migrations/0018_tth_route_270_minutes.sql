-- T-TH feed route takes about 270 minutes (was 180). Only if it's unchanged.
UPDATE tasks SET est_minutes = 270, updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
  WHERE id = 13 AND title = 'T-TH feed route' AND est_minutes = 180;
