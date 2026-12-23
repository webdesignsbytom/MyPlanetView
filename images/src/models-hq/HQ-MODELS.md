# The high-quality landmark models

The landmark models remade in the high-quality look (`hq.py`, the Pisa diorama the user approved
on 25 Nov 2026). They're on the site since 26 Nov 2026 (the user's wish, once the first 150 were
made): `node images/src/tools/landmark-models.mjs` draws a model from its render here wherever
one exists, instead of its toon one in `../models/`; run it again after each new render. Each folder is `<id>/` with `<id>.py`, `model.json` (copied from
`../models/<id>/`), `<id>-1024.png` and `<id>-1024.json`; the `<id>.blend` a render saves stays on this
machine (`.gitignore`: the scripts rebuild it; the user's decision, 26 Nov 2026).

Run one (from its folder): `blender -b --factory-startup -P <id>.py -- <id>-1024.png 1024 <id>.blend 256`
(the last number is the samples; a preview: a smaller size and 32 samples, no `.blend`).

The rules every model keeps (the user's, 25 Nov 2026): the landmark fills the tile; nothing goes over
the base's edge (`render()` prints `OUT OF BOUNDS`; ground pieces through `slab()`); trees and
scenery never hide the landmark from the camera; the landmark stands out from its ground; cartoony
warmth over realism.

Two surfaces lying exactly on each other render black in Cycles (each shadows the other): never let
two pieces share a face where they overlap (a box stacked into another of the same footprint, a slab
on another slab at the same height); set one a hair inside or below the other.

Statues and sculpture come from sculpted or scanned models (`_sources/`, CC0 or CC BY only, credited
in each folder's `SOURCE.md`; the user's decision, 26 Nov 2026): a figure built from code shapes
isn't good enough. `import_model` brings one in, `stand_sourced` cuts it from its base and stands it.

## The standard (the user's, 17 Dec 2026: every model to it, first time)

The bar is Amiens Cathedral, Wat Phra Kaew, the Trevi Fountain, Tōshō-gū and the Hungarian Parliament.
Batch 40 fell short of it on its first try and had to be made again, which is what this section
is for: a model is built to it once, and a request that would lower it gets a warning first.

- **What's on the tile.** The landmark, big and in the middle, and a little scenery for its setting:
  its square or street, a few houses, trees, water, people. Never a whole town with hundreds of
  buildings, never a mountain or a terrain worked up from elevation data: those took hours.
  **A cathedral or church stands alone** on its square, lawn or quay: no houses, loggias or palaces
  beside it; the tile's room goes to drawing it bigger (17 Dec 2026, the user's wish: Šibenik's loggia
  and houses and Roskilde's palace came off, Šibenik drawn larger). Houses are for a clock tower, a
  gate or a small building whose setting is its street.
- **Detail lives on the landmark, always.** Short renders and light scenery never mean a plainer
  landmark. Every hero building gets:
  - its mouldings: a plinth, string courses between storeys, a cornice at the top;
  - windows with frames, sills and hoods, Gothic ones with mullions and tracery, rose windows with
    spokes; doorways set in layered arches or surrounds, never a flat door on a wall;
  - its skyline: pinnacles, finials, crockets, parapets or merlons, chimneys, dormers, ridge turrets,
    lanterns, crosses, weathervanes, as the building has them;
  - its structure: buttresses with their steps, flying buttresses, pilasters, columns with bases and
    capitals, quoins, as the building has them;
  - materials with texture: brick, ashlar, tiles, slates, lead, copper.
  `parts.py` holds these as shared parts, so a model uses them instead of building them again.
- **The base.** The scene's ground is the base's top, flush to its edge: no lip, no smaller disc on
  it. Anything running off the base (a road, a railway, a quay) is cut on one line at the edge, every
  piece of it together. **A landscape's ground and the turf are one piece** (21 Dec 2026, the user's
  report: a terrain laid on the base showed as a second disc with a seam, and one faded down to the
  rim showed a groove round it "like a router cut"): `setup(base=False)` and `hq.py`'s
  `ground_tile(height, mats, pick)`, whose surface runs to the edge and drops straight down the turf's
  depth to the wood in the ground's own material; the height cut straight at the edge, never faded
  down to it, a mountain there cut as the Grand Canyon is (moved onto it the same day: its cut shows
  its bands of rock down the side, `ground_tile`'s `side` function and `side_rows`).
  **Flat ground laid on the base runs over the rim in one piece, level and in its own colour** (22 Dec
  2026, the user's report and rule: the Angel of Independence's lawn and Agra Fort's paving stopped a hair
  inside the edge and above the base's top, so a lip ran round the disc although the rim was painted to
  match): `hq.py`'s `raise_rim`, run with the rim's painting at every render, lifts the base's top from
  where a ground (a `slab()`, an `as_ground()` object, a sea) meets the edge out over the rounded edge to
  that ground's own top, a degree at a time. Nothing to do in a model's script: lay its ground as slabs
  or mark it with `as_ground()`, and never as a raised ring stopping short of the edge with nothing
  marking it as ground. Terrains, and roads laid with `ground=False`, keep their own rules. A model
  rendered before this keeps its lip until it is rendered again. The raised top takes the ground's top
  colour and the side the colour of its cut face; a slab laid on another ground slab (a walkway on its
  bank) counts as ground too, so the rim rises to the top one (the Terracotta Army's rose to its bank
  and left a step); ground up to 1.2 units high (a cliff) is raised; a degree or two the rays miss
  between two degrees of the same ground is filled; and `clip_to_plinth` tidies its outline (points on
  top of each other left holes in the Terracotta Army's walkway at the edge). **A landscape is one
  piece with its base**: `setup(base=False)` and `ground_tile()`, never `terrain()` over the turf, whose
  edge left a ring round Toledo, Uluru and the Wartburg; a river crossing the edge is the ground's own
  level surface in the water's colour (Toledo's Tagus), so it runs out over the edge and down the side.
  **What's on top wraps round the edge** (23 Dec 2026, the user's rule: "you're putting these stone rims
  on everything, like we've cut a circle out of the ground"): the base's side under the rounded edge is
  the top's own colour, down to the wooden band (grass stays grass, sand sand, water water, as on the
  Pont du Gard, the Sydney Opera House and the Taj Mahal), never a cut face of soil, earth or rock
  layers. `hq.py` does it for every model: `ground_tile`'s side takes the top's colour (`side=` is no
  longer used; similar colours on the edge are made one by `even_cut`, so no blocky segments), and
  `raise_rim`'s side takes the ground's top colour, not its cut face's. A glossy top (water) wears a
  matte twin of itself over the edge (`matte_twin`), so the rim shows no shine or light band. Where a
  water body or ice lies on a `ground_tile`'s seabed, `side_as={seabed: water}` makes the edge wear the
  water's colour, not the seabed's.
  **The coloured side band is the wood's height, never taller** (23 Dec 2026, the user's rule: "the
  rims are only supposed to be the same height as the brown base part, not twice the height"; the
  scenery test tile is the example): the ground meets the edge at the turf's top, `G`. `ground_tile`
  brings ground above `G` down to it over a band inside the rim (wider the higher it stands; ground
  below `G`, a river running off the edge, is left alone), and `raise_rim` lifts the rim by a hair at
  most (`RIM_RAISE_MAX`, 0.012). Hills, cliffs, banks, quays and plinths come down inside the rim in
  the model's own script; nothing placed on the ground should stand in that last band.
- **Checked before showing.** A preview at 700 px, a look at it against this list, the black pixels
  counted (two surfaces on each other render black), then the final render.
- **Warning.** If a request would lower any of this (quicker, fewer credits, simpler, less detail),
  Claude says so and what it costs before doing it.

**`parts.py`** (17 Dec 2026): a model laid out in metres with `hq.py`'s `Plan` makes a `Kit(PL)`,
adds parts by role (a name for a material: `'stone'`, `'trim'`, `'glass'` ...), and calls
`K.build({role: material})` before turning the scene. The parts:
- mouldings round any outline: `plinth`, `string_course`, `cornice`, `band` (rings, never slabs);
- openings: `window` (frame, sill, panes, a `cornice` or `pediment` hood), `gothic_window` (mullions,
  tracery oculus, hood mould), `rose`, `portal` (arched orders round a door, a crocketed gable), `row`
  (blind arcades, the arched frieze under brick eaves, galleries);
- structure: `buttress` (stepped, weathered), `flying_buttress`, `pilasters`, `colonnade`, `pediment`;
- skyline: `spire` (crockets, bands, ball, cross), `pinnacle`, `parapet`, `merlons` (with caps), `dome`
  (drum, windows between pilasters, ribs, lantern), `dormer`, `balcony`, `chimney`, `hip`,
  `stepped_gable`, `east_roof` (the curved roofs of China, Korea and Japan: hipped, a pyramid, or
  hip-and-gable with `gable`, tile rolls, ridges, dragon or fish-tail ends; with `hips=False` and no
  rolls a stone pagoda's slab, or with a negative `kick` Bengal's hut roof);
- scenery: `house`, `palm`, `orange_tree`, `railway` and `road` (cut together at the base's edge),
  `clipped`, `boat`, `lamp`, `people`.
A new part goes in `parts.py` when a second model could use it.

## The pilot (25 Nov 2026): 11, done

leaning-tower, big-ben, eiffel-tower, colosseum, taj-mahal, pyramids-of-giza, sydney-opera-house,
saint-basils, neuschwanstein, golden-gate-bridge, mount-fuji

## The first 150 (picked 26 Nov 2026: the most famous first, buildings, statues and structures, a few natural sights)

A `*` marks a model the country maps don't draw (`onMap: false`); it still shows in the landmark
card and the celebration. `[x]` is done (rendered at 1024 px, 256 samples).

1. [x] sagrada-familia, [x] parthenon, [x] statue-of-liberty, [x] great-wall, [x] christ-the-redeemer, [x] machu-picchu, [x] chichen-itza, [x] angkor-wat, [x] petra, [x] stonehenge
2. [x] mont-saint-michel, [x] tower-bridge*, [x] louvre*, [x] notre-dame*, [x] arc-de-triomphe*, [x] brandenburg-gate, [x] st-peters, [x] trevi-fountain*, [x] pantheon*, [x] hagia-sophia
3. [x] burj-khalifa, [x] forbidden-city*, [x] temple-of-heaven*, [x] cn-tower, [x] mount-rushmore, [x] moai, [x] abu-simbel, [x] table-mountain, [x] sydney-harbour-bridge*, [x] uluru
4. [x] alhambra, [x] florence-duomo*, [x] ponte-vecchio*, [x] rialto-bridge*, [x] venice, [x] pompeii, [x] milan-cathedral*, [x] cologne-cathedral, [x] charles-bridge*, [x] prague-castle
5. [x] hungarian-parliament, [x] schonbrunn, [x] blue-mosque*, [x] galata-tower*, [x] edinburgh-castle, [x] buckingham-palace*, [x] westminster-abbey*, [x] tower-of-london*, [x] london-eye*, [x] versailles*
6. [x] sacre-coeur*, [x] chambord, [x] carcassonne, [x] kinderdijk, [x] bryggen, [x] dubrovnik, [x] meteora, [x] santorini, [x] hallstatt, [x] lake-bled
7. [x] peles-castle, [x] bran-castle, [x] spasskaya-tower*, [x] saint-petersburg, [x] grand-place, [x] amsterdam-canals, [x] rijksmuseum*, [x] park-guell*, [x] casa-batllo*, [x] plaza-de-espana*
8. [x] segovia-aqueduct, [x] pont-du-gard, [x] belem-tower, [x] pena-palace*, [x] cordoba-mezquita, [x] seville-giralda, [x] krakow, [x] strasbourg, [x] ephesus, [x] st-stephens*
9. [x] riesenrad*, [x] trulli, [x] valletta, [x] cesky-krumlov, [x] malbork, [x] giants-causeway, [x] cliffs-of-moher, [x] matterhorn, [x] teotihuacan, [x] tikal
10. [x] chateau-frontenac, [x] independence-hall*, [x] alamo, [x] old-havana, [x] panama-canal, [x] iguazu-falls, [x] grand-canyon, [x] bellas-artes*, [x] angel-of-independence*, [x] palenque
11. [x] cartagena, [x] teatro-amazonas, [x] fallingwater, [x] terracotta-army, [x] potala-palace, [x] borobudur, [x] petronas-towers, [x] marina-bay-sands, [x] sheikh-zayed-mosque, [x] golden-temple
12. [x] hawa-mahal, [x] red-fort, [x] gateway-of-india*, [x] humayuns-tomb*, [x] qutb-minar*, [x] himeji-castle, [x] itsukushima, [x] kinkakuji*, [x] fushimi-inari*, [x] hiroshima-peace-memorial*
13. [x] gyeongbokgung, [x] grand-palace-bangkok, [x] wat-arun*, [x] bagan, [x] ha-long-bay, [x] tigers-nest, [x] leshan-buddha, [x] registan, [x] dome-of-the-rock*, [x] western-wall
14. [x] persepolis, [x] naqsh-e-jahan, [x] karnak, [x] victoria-falls, [x] kilimanjaro, [x] lalibela, [x] djenne, [x] hassan-tower, [x] ait-benhaddou, [x] cappadocia
15. [x] mostar, [x] fishermans-bastion*, [x] forth-bridge*, [x] kiyomizu-dera*, [x] summer-palace*, [x] rila, [x] sigiriya, [x] konark, [x] verona-arena, [x] delphi

## The next 10 (picked 27 Nov 2026: the most famous still in the toon look, buildings and structures, one natural sight)

16. [x] tiananmen*, [x] castel-sant-angelo*, [x] agra-fort*, [x] prambanan*, [x] krak-des-chevaliers, [x] pamukkale, [x] toledo, [x] salzburg, [x] bruges, [x] tallinn

## The next 10 (picked 4 Dec 2026: the most famous still in the toon look, buildings and structures)

17. [x] holy-sepulchre*, [x] vittoriano*, [x] chartres, [x] kronborg, [x] chillon, [x] kizhi, [x] boudhanath, [x] nara*, [x] marrakesh, [x] monticello

## The next 10 (picked 9 Dec 2026: the most famous still in the toon look, buildings and structures)

18. [x] canterbury-cathedral, [x] santiago-cathedral, [x] reims, [x] diocletians-palace, [x] macao, [x] wachau, [x] caernarfon-castle, [x] el-jem, [x] cst-mumbai, [x] amber-fort*

## The next 10 (picked 9 Dec 2026: the most famous still in the toon look, buildings and structures)

19. [x] palmyra, [x] masada, [x] baalbek, [x] liberty-bell*, [x] el-escorial*, [x] astronomical-clock*, [x] blenheim, [x] hadrians-wall, [x] fatehpur-sikri*, [x] mesa-verde

## The next 10 (picked 10 Dec 2026: the most famous still in the toon look, buildings and structures)

20. [x] knossos, [x] olympia, [x] church-of-the-nativity, [x] jeronimos*, [x] sanssouci*, [x] dancing-house*, [x] hampi, [x] philae*, [x] mahabodhi, [x] umayyad-mosque

## The next 10 (picked 10 Dec 2026: the most famous still in the toon look, buildings and structures)

21. [x] brasilia, [x] avignon*, [x] bath*, [x] uxmal*, [x] trakai, [x] muhammad-ali-mosque*, [x] hue*, [x] fujian-tulou, [x] great-zimbabwe, [x] epidaurus

## The next 10 (picked 10 Dec 2026: the most famous still in the toon look, buildings and structures)

22. [x] porta-nigra, [x] ziggurat-of-ur, [x] castel-del-monte, [x] bologna-towers, [x] durham*, [x] assisi, [x] wartburg, [x] greenwich*, [x] ironbridge*, [x] ellora

## The next 10 (picked 10 Dec 2026: the most famous still in the toon look, buildings and structures)

23. [x] samarra, [x] villa-savoye*, [x] khajuraho, [x] jantar-mantar*, [x] kathmandu-durbar*, [x] wild-goose-pagoda*, [x] palau-de-la-musica*, [x] san-gimignano*, [x] siena*, [x] bahai-gardens

## The next 10 (picked 10 Dec 2026: the most famous still in the toon look, buildings and structures)

24. [x] shirakawa-go, [x] matera*, [x] hashima, [x] fez-tanneries, [x] chain-bridge*, [x] scott-monument*, [x] shuri-castle, [x] schwerin-castle*, [x] burgos-cathedral, [x] kuwait-towers

## The next 10 (picked 10 Dec 2026: the most famous still in the toon look, buildings and structures)

25. [x] amiens-cathedral, [x] selimiye, [x] brihadeeswarar*, [x] hegra, [x] kazan-kremlin, [x] landwasser-viaduct, [x] holstentor, [x] horyu-ji*, [x] monaco-palace, [x] spis-castle

## The next 10 (picked 10 Dec 2026: the most famous still in the toon look, buildings and structures)

26. [x] timbuktu, [x] cinque-terre*, [x] kotor, [x] bukhara, [x] khiva, [x] ayutthaya*, [x] buda-castle*, [x] hoi-an, [x] kutna-hora, [x] luang-prabang

## The next 10 (picked 10 Dec 2026: the most famous still in the toon look, buildings and structures)

27. [x] porto, [x] warsaw, [x] nikko, [x] riga, [x] valparaiso, [x] shibam, [x] temple-of-the-tooth, [x] lahore-fort, [x] golestan, [x] el-morro

## The next 10 (picked 11 Dec 2026: the most famous still in the toon look, buildings and structures)

28. [x] last-supper, [x] babylon, [x] agrigento, [x] aachen-cathedral, [x] wurzburg, [x] sanchi, [x] shore-temple, [x] rani-ki-vav, [x] kairouan, [x] pfalzgrafenstein

## The next 10 (picked 11 Dec 2026: the most famous still in the toon look, buildings and structures)

29. [x] aleppo-citadel, [x] leptis-magna, [x] meroe, [x] bam-citadel, [x] st-catherines, [x] chogha-zanbil, [x] monte-alban, [x] aksum, [x] maiden-tower, [x] pergamon

## Remade after the user's review (11 Dec 2026)

canterbury-cathedral (the cathedral alone, no houses or gate), chambord (shading in its hollows, a
gravel walk and lawns round it, never ground of its own colour), mont-saint-michel (rebuilt to
Amiens' level of detail: coursed stone, the abbey, ramparts, village and gardens, the bay all round,
St Michael from `_sources/st-michael/` on the spire), wartburg (the castle bigger and in the middle,
the hill and wood lower), brandenburg-gate (Pariser Platz's granite slabs to the base's edge, a paler band down the axis from
edge to edge through the gate, no grass, trees, fountain beds, road or ring of other tiles), grand-canyon
(its rim in the canyon's rock, no grass), pamukkale (a white fan of fluted, dripping basins in three
blues on a dry hillside, the land cut in layers at the edge, the colonnade in clear view with the
pines behind it). What the review taught: the landmark is the most worked thing and in the middle; a
pale building needs shading in its hollows and ground of another colour; rock never stands on a
ring of grass; water meant to surround something has to.

## The next 10 (picked 11 Dec 2026: the most famous still in the toon look, buildings and structures)

30. [x] fontainebleau*, [x] museum-island*, [x] kew-gardens*, [x] caserta*, [x] villa-deste*, [x] hadrians-villa*, [x] mycenae*, [x] shaolin*, [x] leon-cathedral, [x] novodevichy*

`hq.py` gained three helpers with this batch: `sst(a, b, x)` (a smoothstep), `cavity(mat, distance,
low)` (darkens a material in its hollows, by ambient occlusion: what keeps pale walls from reading
flat) and `ashlar(name, base, mortar, vary, w, h, unit, rough)` (coursed blocks `w` by `h` metres;
`unit` is the model's metres-to-tile scale, `S`). Mycenae's lions are a shallow relief built from code
(the gate's relief slab), as Knossos's bull is; no statue stands round Hadrian's Canopus, as no scan
of them is in `_sources/`.

## The next 10 (picked 11 Dec 2026: the most famous still in the toon look, buildings and structures)

31. [x] maison-carree*, [x] villa-rotonda*, [x] newgrange, [x] bauhaus, [x] tivoli, [x] bulguksa, [x] citadelle, [x] rhodes, [x] troy, [x] carthage

Historic Cairo was passed over: its HQ model would have been the Muhammad Ali Mosque again, which has
one of its own, so the Bauhaus took its place. Liberties: Newgrange is drawn smaller across and taller
than it is, so its white quartz face and kerb read; the Bauhaus workshop wing's balconies face the
camera, not east; the Citadelle stands on only the top of its mountain, its courtyard raised so the
fortress reads as one mass; Carthage's Antonine Baths are a simplified plan, drawn smaller, their walls
low so the granite column stands above them; Troy's mound and walls are drawn closer together round the
wooden horse, which stands on a wheeled platform. Bulguksa's roofs use Shaolin's `cn_roof`.

## The next 10 (picked 11 Dec 2026: the most famous still in the toon look, buildings and structures)

32. [x] tower-of-hercules*, [x] urnes-stave-church*, [x] speyer-cathedral, [x] zytglogge, [x] white-tower, [x] visegrad-bridge, [x] speicherstadt, [x] jodrell-bank, [x] el-tajin, [x] drottningholm

The Menin Gate was passed over for the lion on its top, a statue, so Drottningholm took its place. At
the user's wish Urnes' church is drawn 15% bigger than the rest of its scene, and Speyer is turned 20°
further round, so its left side faces the camera more. The Zytglogge stands among fewer houses, one row
each side of the Kramgasse, so the tower can be bigger, and without the street's fountains (statues).
Other liberties: the sea at the Tower of Hercules and the fjord at Urnes run out to the rim of the base.
The Speicherstadt is an idealised junction of two fleets, with the Wasserschloss on the point between
them. Višegrad's town is generic houses, a mosque and its minaret. Jodrell Bank's towers are a
simplified lattice. El Tajín's temple, now lost, is drawn as the reconstructions show it. Drottningholm's
courtyards are left out, its fountain is drawn without its bronze statues, and its steamboat is moored
where it can be seen, behind the palace's left end.

## Six more remade after the user's review (11 Dec 2026)

Hassan Tower, the Grand Palace, Fisherman's Bastion, Buckingham Palace, Brasília and Hadrian's Villa
were remade at the user's word ("more detail, effort, and shading so the buildings dont match the
ground colour"): shading in the hollows of every stone, and ground that stands apart from the
buildings. Hassan Tower's carved panels, arched openings and lattice now stand out. The Grand Palace's
roofs are steeper, its mosaic darker, on grey paving. Fisherman's Bastion now has arched lower walls,
an open upper arcade on columns, towers with corbels and arched windows, darker cobbles on the hill and
trees kept low on the slope. The Matthias Church has buttresses, tracery, a many-sided apse, a Zsolnay
diamond-tile roof, the Béla tower and an openwork spire. The whole church is drawn shorter, and moved to
the middle behind the bastion. Buckingham Palace is drawn bigger: Webb's façade with its giant order,
pediments, balcony, arches and attics, on darker gravel, with red roads, geranium beds and a built-up
Victoria Memorial. Its memorial is drawn nearer than it stands, and its sentry boxes are drawn black.
Brasília has a deeper green lawn, paved plazas, glazing mullions, a roof parapet and proper roads with
lane markings in place of the old loop. Hadrian's Villa gains the Serapeum, a brick half-dome over its
plastered hollow with niches, its dining couch and the channel down to the pool. The pool is set in a
darker gravel walk, and the villa is turned so the curved colonnade is seen from inside.

## Eight more remade after the user's review (11 Dec 2026)

Teotihuacan, the Hawa Mahal, Kraków's Main Square, the Ruins of St Paul's, Malbork, the Panama Canal,
the Petronas Towers and Santiago Cathedral were remade at the user's word. Their notes: "some have a
green ring around them when they are not even on grass", "the petronas towers ... are in a city, but
do have a little grass near them", "the canal ... goes from ocean to ocean", and the others "less like
a blob of colour". The base's rim now wears each scene's own ground: dry grass at Teotihuacan,
pavement in Jaipur, the Rynek's setts in Kraków, calçada waves in Macau, paving round Petronas and
granite flags on the Obradoiro.

- **Teotihuacan:** its terraces have ledges, its stairs have balustrades, and its platforms are in
  talud-tablero, with framed panels.
- **The Hawa Mahal:** each bay has framed latticed windows, pilasters and an eave.
- **Kraków:** St Mary's has buttresses and tracery. St Adalbert's church stands in the square, and the
  tenement houses are drawn round its edge.
- **Macau:** the platform's wall is cut stone, and the shophouses have floor bands, pilasters,
  balconies with railings and shop signs.
- **Malbork:** its roofs are tiled in a lighter red than its brick. It has dark glazed-brick plinths and
  string courses, white frieze panels under the eaves, dormers, corbelled tower parapets, buttresses on
  the river wall and stone window frames. The Nogat runs off the base at both ends.
- **The Panama Canal:** the locks are drawn smaller. Miraflores Lake's channel runs off the base
  upstream and the channel to the Pacific downstream, with banks sloping into the water. The locks
  have gates and rounded wall noses at both ends, and their concrete is cast in courses.
- **Petronas:** the towers are a brighter silver. Streets with lane markings and street trees surround
  them, with city blocks in warm stone colours beyond. KLCC Park and its lake are the green in front.
- **Santiago:** the granite is coursed. The towers have string courses, window hoods, sills, jambs and
  plinths, and the side buildings have cornices, plinths and quoins.

## The next 10 (picked 11 Dec 2026: the most famous still in the toon look, buildings and structures)

33. [x] jameh-isfahan*, [x] arles-arena*, [x] avila*, [x] bamberg, [x] ravenna*, [x] sergiev-posad*, [x] saint-sophia, [x] cape-coast-castle, [x] mohenjo-daro, [x] fourviere

Each iwan of the Jameh Mosque is a deep pointed vault behind its tiled portal, with a stepped muqarnas
hood at its back. The prayer halls are drawn shallower than they are, and the north side lower, so the
courtyard and its pool show over them. Ávila is one corner of its walls with the gate, with generic
houses inside and no cathedral. Arles' arena is drawn smaller in its square. Bamberg's houses on the far
bank are generic. At Ravenna, Galla Placidia's mausoleum is moved round for the view and San Vitale's
narthex is turned with it. The Trinity Lavra is laid out tighter than it is, its bell tower lower and
its gate church moved aside. Saint Sophia's bell tower stands closer and lower. Cape Coast Castle is
compact, with a generic town. At Mohenjo-daro the citadel and the lower town are drawn close together,
and the Great Bath stands in front of the stupa, as the usual view shows them. Fourvière's golden Virgin
is the scanned Madonnina and its St Michael the scanned archangel. Its iron tower is drawn at well under
half its height, and Vieux Lyon is a row of houses along the Saône.

## The next 10 (picked 11 Dec 2026: the most famous still in the toon look, buildings and structures)

34. [x] vizcaya-bridge, [x] regensburg, [x] salamanca, [x] sighisoara, [x] pingyao, [x] stone-town, [x] cuenca-hanging-houses, [x] royal-exhibition-building, [x] taos-pueblo, [x] cordouan

The Vizcaya Bridge's backstays are shorter than they are, so they end on the base. At Regensburg the
cathedral is brought nearer the Stone Bridge, and the Danube is narrower. Salamanca's Roman bridge is
left out. Sighișoara is its Clock Tower and the walls round it, without the Church on the Hill.
Pingyao is drawn as built: a stretch of its wall and gate tower, and the courtyard houses inside. At
Stone Town, the Old Fort and the Palace Museum stand closer to the House of Wonders than they are. The
cliff at Cuenca is lower, the San Pablo bridge's spans are shorter, and the bridge stops at the base's
edge. The Royal Exhibition Building's naves are shorter, and the Hochstetter Fountain has no figures,
as there's no scan of them. At Taos the chapel is moved nearer the North House, and Taos Mountain is
lower. Cordouan's reef is smaller than the real plateau.

## The next 10 (picked 11 Dec 2026: the most famous still in the toon look, buildings and structures)

35. [x] cusco*, [x] historic-cairo*, [x] sanaa, [x] menin-gate, [x] graz-clock-tower, [x] guaita-tower, [x] vaduz-castle, [x] fort-jesus, [x] yazd, [x] suomenlinna

Cusco's Plaza de Armas is smaller than it is, its fountain has no statue, as there's no scan of it,
and La Compañía is left out. Cairo's citadel spur and the city below it are pressed together, and
the al-Nasir Muhammad Mosque is moved to the south-east. Sana'a's walls are one arc with Bab al-Yemen,
and its mosque is a generic one. The Menin Gate's lion is left out, the moat is narrower and the town's
houses are generic; its walls and road follow the ground down to the base's edge. The Schlossberg at
Graz is far lower than it is, the Clock Tower is drawn 1.4 times larger, and the Glockenturm is
simplified. Guaita's cliff is far lower, the Cesta and the Montale are left out, and the town is
smaller. Vaduz Castle's ledge is far lower, and St. Florin and the snowy Alps are left out. Fort
Jesus's plan is simplified to a square with an arrowhead bastion at each corner, without its moat,
and the Old Town's houses are generic. The Jameh Mosque of Yazd is drawn shorter than it is, its dome
chamber stands straight behind the main iwan, and the old town is packed close round it, with two
windcatchers on the mosque's roof. Suomenlinna is drawn on one island with a simplified trace, its
islands are smaller, and the church keeps its later Lutheran look.

## The next 10 (picked 11 Dec 2026: the most famous still in the toon look, buildings and structures)

36. [x] willemstad, [x] salvador, [x] lima, [x] quito, [x] antigua-guatemala, [x] bom-jesus-goa, [x] bom-jesus-braga, [x] echmiatsin, [x] mir-castle, [x] omar-ali-saifuddien-mosque

Willemstad's bay is narrower and its pontoon bridge shorter, Otrobanda is a quay, and the houses behind
the waterfront are generic. At Salvador the escarpment and the Lacerda Elevator are lower, the bay is
narrower, and the São Marcelo fort is nearer. Lima's Plaza Mayor is smaller, its west and south sides
are left open, and a street runs in front. Quito's Basílica del Voto Nacional is lower and shorter,
and the Panecillo and the volcano are brought close. At Antigua the volcano stands right behind the
town and is far smaller, and the blocks are shorter (remade on the user's review, with more detail).
At Bom Jesus in Goa the Sé Cathedral is brought nearer and drawn smaller, and the nave is shorter.
Braga's hill is lower, the stairway shorter, and the funicular brought in beside it. Etchmiadzin's
court is smaller, with fewer buildings standing closer together, and its gate is moved off the bell
tower's line. Mir Castle's courtyard is smaller, its gate tower turned to the front, and the pond
brought close. At the Omar Ali Saifuddien Mosque the terrace and the hall are smaller, the minaret
stands on the terrace beside the hall, the river is brought round the back and the west of the
lagoon, and Kampong Ayer's houses stand close, a short walkway out to them.

## The next 10 (picked 11 Dec 2026: the most famous still in the toon look, buildings and structures)

37. [x] skellig-michael, [x] minaret-of-jam, [x] gobekli-tepe, [x] galle-fort, [x] melaka, [x] fountains-abbey, [x] carnac, [x] mogao-caves, [x] ohrid, [x] coimbra

Skellig Michael is far smaller than it is, its peaks steeper, and the monastery and Little Skellig are
brought close. The Minaret of Jam's valley is narrower and its mountains lower. Göbekli Tepe's
enclosures are drawn close together, the tell is lower, and the front of the shelter's roof is left off
so the pillars show. Galle Fort is one corner of the fort, its streets closer together than they are.
At Melaka the square, the river and St Paul's Hill are brought together. Fountains Abbey's church and
ranges are a little shorter. Carnac's Ménec alignments are far shorter than their kilometre, and the
Saint-Michel tumulus is brought close. The Mogao Caves' cliff is far shorter than its mile. Kaneo at
Ohrid is a handful of houses by its beach. Coimbra's hill is lower and the Paço das Escolas smaller,
the Joanina's portal faces the terrace from the west wing's south end, and the town's houses are
generic.

## The next 10 (picked 12 Dec 2026: the most famous still in the toon look, buildings and structures)

38. [x] sukhothai, [x] albi, [x] batalha, [x] place-stanislas, [x] lviv, [x] visby, [x] vilnius, [x] merida-theatre, [x] svaneti-towers, [x] geghard

Sukhothai's Wat Mahathat stands in a far smaller enclosure than its own, its halls and chedis close
together, and both Buddhas are the scanned Burmese Buddha. At Albi the Pont Vieux runs off the base
after a few arches, and the town's houses are generic. Batalha's square is smaller, the town's houses
are generic, and Nuno Álvares Pereira is the scanned Napoleon on horseback. At Place Stanislas the Arc
Héré is drawn nearer, and Stanislas, Fame and the fountains' figures are the scanned St John of
Nepomuk and Madonnina. Lviv's old town round the square is generic, and its four gods are the same two
scans. Visby's ground is lower than the real one, and the cathedral, the ruins and the wall stand
nearer together. Vilnius's Gediminas Hill is lower (30 metres, not 48) and nearer, the Neris is
brought close, and the saints are the two scans. Mérida's theatre faces the way OpenStreetMap's
outline of the ruins has it; its summa cavea is simplified, the slope it is set into is gentle, and
the two scans stand in for Ceres, Pluto and Proserpina. Shkhara stands far nearer Ushguli and far
lower than it is, and the village is one cluster of towers and houses. At Geghard the Goght is drawn
20 metres nearer, its gorge is shallower and the hill behind lower, and the cells' range is cut by
the base's edge; the cross-stones are plain slabs with their crosses, not their carving.

## The next 100 (picked 17 Dec 2026: single buildings, monuments and structures only)

The user's wish, 17 Dec 2026: no more mountains, natural sites or whole towns, whose hundreds of
buildings took over an hour each. Every one below is a building, a monument or a structure with its
own ground, and each one's ground is the base's top, flush to its edge with no lip (the same day).
Statues are left off unless a scan stands in for them.
The models on no batch yet, still in the cartoon look, are listed in `NOT-PLANNED.md`.

40. [x] voronet, [x] mafra, [x] roskilde, [x] noto, [x] sibenik, [x] lonja-valencia, [x] fagus-factory, [x] villa-tugendhat, [x] rietveld-schroder, [x] nice
41. [x] centennial-hall, [x] darmstadt, [x] zollverein, [x] stralsund, [x] torun, [x] tournai, [x] vezelay, [x] st-gall, [x] pannonhalma, [x] poblet
42. [x] guadalupe, [x] aljaferia, [x] evora, [x] tarraco, [x] euphrasian, [x] litomysl, [x] zelena-hora, [x] churches-of-peace, [x] petajavesi, [x] saint-savin
43. [x] vall-de-boi, [x] mustair, [x] le-havre, [x] chernivtsi, [x] boyana, [x] horezu, [x] studenica, [x] gracanica, [x] gelati, [x] mtskheta
44. [x] haghpat, [x] patmos, [x] triple-bridge, [x] boat-lifts, [x] verla, [x] wouda, [x] grimeton, [x] endless-column, [x] elvas, [x] fiat-tagliero
45. [x] bursa, [x] divrigi, [x] ani, [x] st-thaddeus, [x] soltaniyeh, [x] gonbad-e-qabus, [x] sheikh-safi, [x] sheki, [x] yasawi, [x] kunya-urgench
46. [x] merv, [x] bahla-fort, [x] al-zubarah, [x] qalat-al-bahrain, [x] quseir-amra, [x] bosra, [x] byblos, [x] hatra, [x] saint-simeon, [x] muliaage-palace
47. [x] chusonji, [x] mireuksa, [x] temple-of-confucius, [x] jiangjun-tomb, [x] anuradhapura, [x] bagerhat, [x] paharpur, [x] lumbini, [x] ramappa, [x] pattadakal
48. [x] sarnath, [x] koh-ker, [x] sambor-prei-kuk, [x] nakhon-si-thammarat, [x] paoay-church, [x] port-arthur, [x] kourou-space-centre, [x] california-lighthouse, [x] hospicio-cabanas, [x] trinidad-mission
49. [x] gondar, [x] tomb-of-askia, [x] kasubi-tombs, [x] malabo-cathedral, [x] timgad, [x] sabratha, [x] pile-dwellings, [x] ouro-preto, [x] lanse-aux-meadows, [x] ggantija

Batch 40 is laid out in metres with `hq.py`'s `Plan` (boxes, prisms and windows placed in metres).
Voroneț's saints are rows of painted panels, not figures, and its churchyard is drawn smaller. Mafra's
front is about 20 m shorter and its courtyards and rear range simplified. Roskilde's chapels are three
of its several. Noto's nave is shorter and the palazzi either side generic. Šibenik's square and
harbour are drawn nearer, the frieze of heads left out. The Lonja's columns inside aren't drawn.
Fagus's workshop hall is smaller than it is. Villa Tugendhat's slope is gentler. The Rietveld Schröder
House has one neighbour in place of its terrace. The Negresco's neighbours are generic.

Batch 41 is laid out the same way. Centennial Hall's pergola and pond are drawn nearer the hall.
Darmstadt's tower has its corner windows round the other corner, and the Russian Chapel and the
artists' houses are left out. Zollverein is Shaft XII's headframe over one shaft hall and two engine
houses, not the whole colliery. Stralsund's town hall is drawn without St Nicholas behind it. Toruń's
tower ends in today's viewing gallery and bartizans, not its lost spire. Tournai's Gothic choir and
Vézelay's nave are each shorter than they are. St Gall's abbey buildings and library are left out.
Pannonhalma's two ranges either side of the tower stand in for the abbey's many, the library's portico
on one of them. Poblet's cloister and ranges are left out, and its bell tower stands beside the nave.

Batch 42 is laid out the same way. Guadalupe's monastery ranges and Santa Ana tower stand nearer the
front, its cloister left out. The Aljafería's walls are lower (9.5 metres) and its palace further back,
so the court shows; its moat is drawn level, not sunk, and the parliament's modern rooms are left out.
Tarraco's amphitheatre is smaller than it is. The Euphrasian's bell tower stands north of the
baptistery, not west of it, its nave is shorter and the bishop's palace left out. Litomyšl's front
range is drawn lower so the arcades show, and its sgraffito is plain panels without their pictures.
Zelená Hora's cloister is smaller and nearer the church. Świdnica's porches are four, and its bell
tower is framed like the church. Petäjävesi's lake is brought beside the churchyard. Saint-Savin's
abbey buildings are left out and the Pont-Vieux drawn nearer.

Batch 43 is laid out the same way, and brought `parts.py` its apse (round or many-sided, with lesenes,
an arched frieze and windows), Lombard band and arched frieze, used by most of the ten. Taüll's
churchyard wall is drawn round it, the village left out. Müstair's convent is two of its ranges and the
Planta tower, its Holy Cross chapel left out. St Joseph's at Le Havre stands in a planted square in
place of Perret's housing blocks, and its glass is brighter than it looks by day. Chernivtsi's three
wings are drawn nearer together round a smaller court, and its tiled roofs are banded, not in their
own patterns. Boyana's cloisonné is drawn as stone with brick joints. Horezu's court is open on two
sides, its west and front ranges left out and its gate tower moved to the back corner, so the church
shows. Studenica's other churches are the King's Church alone, and its round wall is drawn smaller.
Gračanica's exonarthex is left out and its wall is an octagon. Gelati's buildings stand nearer the
cathedral, St Nicholas behind it, and the Academy's ruins are left out. Jvari's hilltop is a level
terrace inside its ruined wall, and the Small Church of Jvari is left out.

Batch 44 is laid out the same way. Haghpat is the church, its gavit, bell tower, refectory and St
Gregory's chapel, the library and the other halls left out. Patmos is the monastery on its hilltop with
a few of Chora's houses and one windmill, the town left out. Plečnik's Ljubljana is the Triple Bridge,
the Franciscan church and the Prešeren monument, the church's nave shortened so it fits behind the
bridges. The Canal du Centre is lift no. 1 alone, its upper reach on a masonry bank. Verla's buildings
stand nearer each other along one river. Wouda's 60-metre chimney is kept, so the station looks small
beside it. Grimeton shows three of its six towers, 50 metres apart instead of 380. The Endless Column
stands in a park of its own, the rest of Brâncuși's ensemble left out. Elvas is the Forte da Graça
alone, smaller than it is, with three ravelins and its ditch rounded at the bastions' points.

Batch 45 is laid out the same way. Bursa's Green Mosque and Green Tomb stand nearer each other than they
do, the tomb on a terrace of its own. Divriği is the mosque and hospital on a paved terrace, the castle
and the town left out. Ani is the Cathedral, the standing half of the Holy Redeemer and a stretch of the
walls with two towers, all nearer each other than they are; the other churches are left out. St
Thaddeus's enclosure is drawn smaller, its monks' rooms only along the far wall, its gate moved beside the
west front so the portal shows. Soltaniyeh's dome is drawn with all the tiles it has partly lost, and its
eight minarets whole. Gonbad-e Qabus stands on a low mound in its park. Sheikh Safi is the great court,
the Dar al-Huffaz, the Allah-Allah tower and Shah Ismail's tomb, the Chini Khaneh, the Jannat Sara and the
other courts left out. Sheki's fortress is one stretch of wall and a tower. Kunya-Urgench's three
monuments stand much nearer each other than they do, the other mausoleums left out.

Batch 46 is laid out the same way. Merv's Sultan Sanjar mausoleum and Great Kyz Kala stand side by side,
though they are far apart in the oasis, the other monuments left out. Bahla Fort is drawn more compact
than it is, its outer walls brought in round the keep, and the oasis is a few palms. Qal'at al-Bahrain's
fort is drawn larger against its tell than it is, the tell's top a level terrace with two of the dig's
trenches, and the Gulf a strip behind it. Quseir Amra is the hall, its bath house and the well with
its wheel, the wadi a strip of gravel. Bosra's citadel is drawn as seven of its towers round the theatre, the seats' near side kept
low enough that the stage shows over it. Byblos is the castle with the Roman colonnade and the Obelisk
Temple brought next to it, the harbour and the rest of the city left out. Hatra is the great temple's
facade of iwans, a stretch of its court and the small temple, with a short stretch of the city wall.
Saint Simeon's four basilicas are drawn shorter than they are, and the monastery and the baptistery are
left out. Muliaage is the palace in its garden alone, without the Friday Mosque and the town round it.

Batch 47 is laid out the same way, and brought `parts.py` its East Asian roof. Chūson-ji's Golden Hall is
drawn in the open, out of the hall built round it to shelter it, so it shows. Mireuksa's rebuilt east
pagoda is drawn nearer the west one than it stands, the temple's halls left out. The Temple of
Confucius is the Dacheng Hall with the Apricot Altar drawn to one side of the way up to it, the stele
pavilions and the courtyard's galleries left out. The Jiangjun Tomb's attendant tomb is drawn nearer
than it stands, the hills along the Yalu left out. Anuradhapura's Ruwanwelisaya stands on a terrace drawn
smaller than it is, its elephant wall with fewer elephants. Paharpur's square of monks' cells is drawn much
smaller than it is round the temple. Pattadakal is the Virupaksha temple and two of the smaller temples,
drawn nearer to it than they stand, the rest of the group left out.

Batch 48 is laid out the same way. Sarnath's Dhamek Stupa stands with the monastery ruins, the Dharmarajika's
rings, the Mulagandhakuti's walls and the stump of Ashoka's pillar drawn round it, nearer than they are. Koh Ker's
Prasat Thom is drawn with its enclosure wall and a little of the forest. Sambor Prei Kuk is three of its towers,
drawn nearer each other than they stand. Nakhon Si Thammarat's chedi has its cloister drawn smaller than it is,
with fewer of the little chedis. Paoay Church is drawn a little shorter than it is. Port Arthur's church stands
far nearer the Penitentiary than it does, and the Penitentiary is drawn much shorter. At Kourou the water tower
and the propellant tanks stand far nearer the pad than they do, and the water tower and lightning masts are drawn
shorter, so the Ariane 5 stays the tallest thing. The California Lighthouse's house and the sea are drawn nearer
the tower. Hospicio Cabañas has five courtyards of its twenty-three, the whole building drawn much smaller. At
Trinidad the church is drawn much shorter and the plaza much smaller, with two rows of the Guaraní houses.

Batch 49 (22 Dec 2026) is laid out the same way, and brought `hq.py` its `thatch()`, straw streaking down a roof or a
dome, used by Kasubi and the pile dwellings. Gondar is Fasilides' Castle with a stretch of the compound's wall, the
compound's other castles left out. The Tomb of Askia's court is drawn smaller, its two mosques nearer the pyramid,
and the cemetery is left out. Kasubi's great house is drawn a little taller than it is and its court smaller, the
court's houses round ones. Malabo's nave is shorter, and a few palms stand behind it on the square. Timgad's arch
has the colonnade's broken columns and the shops' walls drawn nearer the street than they are. Sabratha's outer
arcades are drawn all the way round the cavea, though only part of them stands, and its portico is one row of
broken columns. The pile dwellings are six of the museum's houses, nearer each other than they stand. Ouro Preto's
carving is drawn simply, the medallion of Saint Francis a relief of a few shapes, and the square's houses are left
out. At L'Anse aux Meadows the three rebuilt houses stand nearer each other and the bay, the excavated remains left
out. Ġgantija's two temples are drawn with two pairs of apses and an end apse each, round a central court.

Zamość (19 Dec 2026) is the first model made outside these batches: ChatGPT built it with `hq.py` and `parts.py`
unchanged, the user chose it for the site, and it was rendered here on Blender 5.2 with the denoiser.
Wallblake House, the White City and Zabid (19 Dec 2026) came the same way, the three of ChatGPT's next eight the
user passed. Wallblake House is the main house without the rest of the plantation. The White City is one
International Style block standing for all of them, not a particular building. Zabid is the Asha'ir Mosque alone,
without the town round it.

Twelve more (19 Dec 2026) came the same way, ChatGPT's second round, which the user passed: Wat Phou, Xanthos,
the Xixia Imperial Tombs and Zhangjiajie, remade, then Vatnajökull, Vigan, the Viñales Valley, Virunga, Vlkolínec,
Volcanoes National Park, Volunteer Point and Wadi Rum. Wat Phou is the Khmer brick shrine. Xanthos is two pillar
tombs in front of the theatre. The Xixia tomb is one stepped, eight-sided tower with its beam holes. Zhangjiajie is a
few sandstone pillars with the Bailong lift.

Eight more (20 Dec 2026) came the same way, ChatGPT's third round, which the user passed (its other four, Wat Phou,
Xanthos, the Xixia tombs and Zhangjiajie, were the second round's files again): Thimlich Ohinga, Þingvellir,
Tiwanaku, Tlacotalpan, Tongariro, Torres del Paine, Tràng An and Trinidad. Thimlich Ohinga is its rings of dry-stone
walls. Þingvellir is the rift wall, the river and the white church and farmhouse. Tiwanaku is the red walled
enclosures with the Gate of the Sun. Tongariro is the grey peaks, the red crater and the emerald lakes. Torres del
Paine is the three towers over a lake. Tràng An is limestone towers in the water with a temple and boats.

The US map's last seven (21 Dec 2026, the user's wish: "all the remaining models in the usa ... hq
versions") were built here. Some are natural sites, which the user asked for by name, so they are
drawn as stylised shapes, without elevation data, each on `ground_tile`:
- Half Dome: its sheer face turned side-on to the camera, its back banded in exfoliated sheets, over
  the valley, Mirror Lake and Tenaya Creek with their pines.
- Old Faithful: erupting over its sinter mound, the runoff stained orange, the boardwalk with its
  crowd, the lodgepole pines.
- Kīlauea: the caldera, with Halemaʻumaʻu's lava lake glowing through its crust; the plume, the
  sulphur banks, the flows down the shield and the ʻōhiʻa forest.
- The Great Smoky Mountains: ridge after ridge, bluer in the haze, with a fog layer in the hollow and
  Clingmans Dome's tower.
- The Everglades: sawgrass and sloughs, a hammock with sabal palms, a cypress dome, Shark Valley's
  tower, alligators, an egret, a heron and an airboat.
- Cahokia: the city about 1100, as the site's museum shows it. Today's site is a grass mound on a
  mown field, and modelled that way it came out bare. Monks Mound is in clay, its terraces crisp,
  with pale trodden tops; its slopes are built in courses, each a riser and a narrow lighter ledge,
  because flat colour bands read as "smooth mud" from a distance (the user). It has its summit
  building and fence and a log stair; there are houses of poles and thatch and the chunkey yard. The stockade came off at the
  user's word ("this pointless fence").
- Pueblo Bonito: its D of roofless rooms in tiers with T doors, the great and small kivas, the canyon
  wall and the boulders of Threatening Rock.

The Smokies' and Cahokia's heights are drawn taller than they are.

## The next 10 (picked 22 Dec 2026: the most famous still in the toon look, single buildings and structures)

50. [x] stupinigi, [x] santo-domingo, [x] thang-long, [x] rohtas, [x] barumini, [x] nan-madol, [x] agadez, [x] dougga, [x] san-pedro-de-la-roca, [x] preah-vihear

Batch 50 (22 Dec 2026) is laid out the same way. Stupinigi's bronze stag is left off its roof (the set's statues come only from scans), its four wings are built straight and turned onto the diagonals, and the low wings round the court of honour are drawn far shorter than they are. Santo Domingo is the Alcázar de Colón alone, a little shorter than it is, on the Plaza de España. Thang Long is Đoan Môn, the citadel's south gate; the Flag Tower is left out. Rohtas is the Sohail Gate with a short stretch of the fort's walls either side. Barumini's village round the nuraghe is drawn as fewer huts than there are. Nan Madol is Nandauwas alone on its islet, its outer wall rising at the corners. Agadez keeps only the houses at the square's sides, so nothing hides the prayer hall. Dougga is the Capitol, the ruins round it drawn fewer than they are. San Pedro de la Roca has fewer terraces and a lower headland than it has. Preah Vihear's axis runs across the view from the great stairway (left) to the sanctuary (right), its causeways drawn far shorter than they are (the whole is some 800 metres), the sanctuary's tower fallen to its lower storey.

## The next 5 (picked 22 Dec 2026, the same way)

51. [x] maramures, [x] essaouira, [x] diriyah, [x] copan, [x] djemila

Batch 51 (22 Dec 2026) is laid out the same way. Maramureș is one church standing for the group, its spire's four little corner spires and its churchyard's crosses drawn plainly. Essaouira is the Skala de la Ville's rampart and its bastion, the medina behind cut to three houses. Diriyah is the Salwa Palace, drawn with fewer blocks than it has. Copán's carved stelae, the ball court's macaw heads and the seated figures on the Hieroglyphic Stairway are left out (the set's statues come only from scans), and so is the modern roof over the stairway; its ball court is drawn nearer the temple than it is. Djémila's arch and Septimian temple are drawn nearer each other than they are, the temple's pediment left off, as it is lost.

## The next 5 (picked 22 Dec 2026, single buildings and structures)

52. [x] hvalsey, [x] chinguetti, [x] bellinzona, [x] chiloe-churches, [x] semmering

Batch 52 (22 Dec 2026), each with its ground one piece with the base (`ground_tile`). Hattusa's Lion Gate was passed over, as its lions are carved figures and the set's figures come only from scans. Hvalsey's farm halls are drawn as tumbled footings, the fell behind cut short, and the visitors' landing stage and boat added. Chinguetti is the Friday mosque alone, its old town's houses left out but for a few dry-stone walls. Bellinzona is Castelgrande on a rock drawn lower than it is, the town at its foot left out. Chiloé is one church standing for the group, its village's houses and palafitos left out. The Kalte Rinne viaduct is drawn shorter and lower than it is, with tunnels at both ends.

## The next 10 (picked 22 Dec 2026, single buildings and structures)

53. [x] nessebar, [x] troodos, [x] paramaribo, [x] saint-louis, [x] goree, [x] lednice, [x] port-royal, [x] umm-er-rasas, [x] haeinsa, [x] brimstone-hill

Batch 53 (22 Dec 2026), each with its ground one piece with the base (`ground_tile`). The Old Fortress of Corfu was passed over for Gorée, as it is two rocky peaks. Nessebar is the Church of Christ Pantocrator alone, its old town left out. Troodos is one of its painted churches, Asinou's, standing for the group. Paramaribo is the cathedral alone. Saint-Louis is the Faidherbe Bridge drawn shorter, the town on its island left out. Gorée is the House of Slaves, the island's other houses left out. Lednice is the garden front and the palm house, the courtyard, the riding school and the park's minaret left out. Port Royal is Fort Charles with the Giddy House, the drowned town left out. Umm er-Rasas is the stylite tower with the ruined church at its foot, the walled camp and its mosaics left out. Haeinsa is the Janggyeong Panjeon with one stone pagoda, the main hall left out. Brimstone Hill is Fort George on a hill drawn lower than it is, the fortress's other works left out.

## The next 10 (picked 22 Dec 2026, single buildings and structures)

54. [ ] talayotic-menorca, [ ] haamonga, [ ] qalhat, [ ] anjar, [ ] humberstone, [ ] koutammakou, [ ] mbanza-kongo, [ ] cidade-velha, [ ] bridgetown, [ ] jelling

55. [ ] nelsons-dockyard, [ ] kunta-kinteh-island, [ ] cornwall-mines, [ ] falun, [ ] gammelstad, [ ] lugo-walls, [ ] botanic-gardens, [ ] historic-jeddah, [ ] abomey, [ ] asante-shrine

## Scenery helpers (`scenery.py`, 23 Dec 2026)

Ready-made scenery for landscapes, so no model draws a river as a canal, trees as an even scatter or
broccoli, rock in stripes or onion rings, ground as flat paint, a fir or a peak as a cone, or a cliff
sheared off at the rim again. `from scenery import *` after `from hq import *`. Everything is in tile
units (the base's radius 1.5, heights above `G`) and keeps inside the edge. The test tile, every piece
on one landscape: `scenery-test/` (`scenery-test-700.png`).

The order: `setup(base=False)`; `land = Land()`; the ground features (`mountain`, `cliff` raise it,
then `meander_river` carves it); `land.build()` (the ground tile, water, reeds, talus); then `wood`,
then `grass_drifts`, each keeping off what came before. `land.z(x, y)` is the finished ground's height
for placing anything else; `land.clear(x, y, r)` whether a spot is free.

- `Land(base=None, grass=(colour, second tone), earth, cut)`: the ground, one piece with the base
  (`ground_tile`); `base(x, y)` its height before the features (a gentle meadow by default);
  `land.build(rings=300, segs=900)`.
- `meander_river(land, points, width=0.09, depth=0.03, level=-0.025, wiggle=1.0, seed=3, bar='sand', reeds=140, riffles=2, colour='#4a857c', reed_h=None)`:
  a river from upstream to downstream about `points` (its general line; an end at or past the edge
  runs off the tile in a flat matte cut, no lip): meanders of wandering length and skew, its width
  varying, a cut bank of bare earth outside each bend, a sand or pebble bar inside, low soft banks
  with sedges in drifts, riffles of white water over stones, stones along its edges. Keep the ground
  round it above `level`. `meander_river(land, [(1.7, -0.1), (0.0, -0.5), (-1.7, -0.9)], bar='pebble')`
- `cliff(land, points, height=0.22, seed=7, colours=(four rocks), talus='#8a8070', fade=0.3, back=0.5)`
  (also `rock_wall`): an escarpment along `points`, its high ground on the left looking along them
  (run the points so the face looks at the camera): beds that thicken, thin and pinch out, the hard
  ones jointed into blocks and standing out, buttresses and gullies, talus cones below the gullies
  with fallen blocks; its ends lose height into slopes inside the tile and it dies away before the
  edge. `cliff(land, [(-1.2, 0.0), (-0.4, 0.12), (-0.1, 0.5)], height=0.2)`
- `mountain(land, centre, radius=0.6, height=0.55, seed=5, snowline=0.45, ribs=7, rock=(two), snow, scree)`:
  a massif: a bent main crest with its summit and a shoulder, kinked spurs off it, ribs and couloirs
  down the faces, ledges where dipping beds cross them; snow crisp-edged on the shelves, down the
  couloirs and on the gentler upper slopes; wholly inside the tile (`radius` cut to fit, with a
  printed note). `mountain(land, (0.45, 0.6), 0.55, 0.5)`
- `wood(land=None, area=None, kind='broadleaf', size=0.045, density=1.0, cap=260, seed=21, colours=None, edge=0.35, gaps=0.3, trunks=True, avoid=None)`:
  a wood in `area` (`(cx, cy, r)`, a polygon, a mask function, or None for the whole tile): a ragged
  edge, a few strays, glades, clumps and thinner stands; overlapping crowns of mixed size in three
  toned groups, taller in the middle, trunks at the edge. `kind`: `'broadleaf'`, `'conifer'` (narrow,
  ragged, drooping layered tiers) or `'mixed'`; `size` a crown's radius. Leave `land` out on a flat
  base; `avoid(x, y, r)` keeps the landmark clear. `wood(land, (-0.8, 0.7, 0.4), kind='conifer', size=0.03)`
- `grass_drifts(land=None, area=None, size=0.028, density=1.0, cap=380, seed=31, colours=(three tones), avoid=None)`:
  tussocks in drifts that thicken and thin, a stray or two, bare ground between. `grass_drifts(land)`
