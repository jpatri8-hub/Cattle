-- v14: Property check stops in A-Z order (the live guide had been edited, so
-- 0011's sort skipped it). Applies only if the guide is still exactly as it
-- was read from the live database; needs already tapped on the open Property
-- check move with their stops.

UPDATE tasks SET guide_checks = CASE WHEN guide_checks = '{"steps":[],"followups":[3,21,33],"good":[]}' THEN '{"steps":[],"followups":[0,19,40],"good":[]}' ELSE NULL END
  WHERE status = 'open' AND guide_checks IS NOT NULL
    AND guide_id = (SELECT id FROM guides WHERE title = 'Property check' AND body = 'Check each property and tick what it needs. When you mark this complete, the needs are added to the grouped to-dos (one per supply), the same as the feed routes.

## Sharpers
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Austin''s
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Lake Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Church Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Horse Field
[ ] Hay -> Put out hay

## Behind the Barn
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Weaning Pen
[ ] Hay -> Put out hay

## Sage Hill Well Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sage Hill Front Field
[ ] Liquid feed -> Put out liquid feed

## Sage Hill Grass Trap
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral

## Sage Hill Past Blown Down Barn
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sage Hill Past Iron Gates
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Kill Cow Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sterling East (yearling bulls)
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sterling House Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Dr. Berry''s
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral

## State Line North
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## State Line South
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Woodville Middle Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Woodville Catfish Pond Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed');

UPDATE guides SET body = 'Check each property and tick what it needs. When you mark this complete, the needs are added to the grouped to-dos (one per supply), the same as the feed routes.

## Austin''s
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Behind the Barn
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Church Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Dr. Berry''s
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral

## Horse Field
[ ] Hay -> Put out hay

## Kill Cow Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Lake Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sage Hill Front Field
[ ] Liquid feed -> Put out liquid feed

## Sage Hill Grass Trap
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral

## Sage Hill Past Blown Down Barn
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sage Hill Past Iron Gates
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sage Hill Well Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sharpers
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## State Line North
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## State Line South
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sterling East (yearling bulls)
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sterling House Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Weaning Pen
[ ] Hay -> Put out hay

## Woodville Catfish Pond Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Woodville Middle Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed', updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now')
  WHERE title = 'Property check' AND body = 'Check each property and tick what it needs. When you mark this complete, the needs are added to the grouped to-dos (one per supply), the same as the feed routes.

## Sharpers
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Austin''s
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Lake Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Church Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Horse Field
[ ] Hay -> Put out hay

## Behind the Barn
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Weaning Pen
[ ] Hay -> Put out hay

## Sage Hill Well Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sage Hill Front Field
[ ] Liquid feed -> Put out liquid feed

## Sage Hill Grass Trap
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral

## Sage Hill Past Blown Down Barn
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sage Hill Past Iron Gates
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Kill Cow Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sterling East (yearling bulls)
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Sterling House Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Dr. Berry''s
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral

## State Line North
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## State Line South
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Woodville Middle Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed

## Woodville Catfish Pond Field
[ ] Hay -> Put out hay
[ ] Mineral -> Put out mineral
[ ] Liquid feed -> Put out liquid feed';
