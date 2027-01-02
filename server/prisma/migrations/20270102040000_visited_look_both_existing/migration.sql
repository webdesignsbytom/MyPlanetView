-- Every map made before shows the places been to with a colour and a badge too, as a new map does
-- since 20270102030000_visited_look_both (2 Jan 2027, the user's wish: "add the migration for every
-- map"). A map set to the badge alone on purpose can't be told from one left as it was: both change.
UPDATE "travel_map" SET "visitedLook" = 'BOTH' WHERE "visitedLook" = 'BADGE';
