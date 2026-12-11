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
