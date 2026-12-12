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
