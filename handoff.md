# Kshetra Darshan handoff

Updated 2 December 2026 after rebuilding Koneswaram’s paired sanctuary and wall-niche route.

At Koneswaram the east ledge now has the photographed painted Ravana statue with joined palms, a tall crown, indigo scarf, veena and coin offerings inside the green-screened platform. The teleport lands on the visitor terrace outside the enclosure. The current interior bays, exact cliff measurements and ancient Shankari sacred form remain unresolved.

The Koneswaram forecourt now includes the asymmetric blessing pose of the gilded Shiva statue, the blue-grey rubble mound and its smaller golden figures. The separate open pavilion next to the gopuram follows the dated frontal photograph. Fine sculptural identities and measured dimensions still require field documentation.

The hall now has an east entrance, a paired central Koneswarar and Mathumai sanctuary, and five labeled wall reliefs in the documented clockwise order. The Mathumai study follows the temple’s 2015 procession photos. The eyewitness account also records the Shankari painting, the small bronze lingam, Nataraja, Parvati, Sandeswarar, the Vasantha Mandapam’s festival images, Vairavar and the four Nayanmars. Those stops, original surfaces and exact positions still need further reconstruction.

Pandua follows the Archaeological Survey of India’s site plans, historical measurements and present-day photographs. The model has the fluted minaret and its repaired crown, the surviving Bari Masjid arcades, mihrabs, carved mimbar and reused basalt columns. Six places are mapped for viewing. The original Shrinkhala shrine and sacred form remain unresolved.

Kanchi’s Vasantha Mandapam follows the restoration plan’s separate terrace, roof, stairs and inner dais. Four studies follow the Kanchi Peetam’s Ramayana relief photographs, with their in-game grouping marked as approximate. The Adi Shankaracharya study follows the archaeological description of the seated figure and six pedestal attendants. The second Vishnu shrine and the two Kamakoti Peetham inscriptions are searchable. Their exact locations await verification.

Mahur uses the district’s five-by-four-foot dimensions and photograph for the Renuka mask. The map lands visitors at the Sabha Mandapa outside the silver-clad doorway. The heritage panel credits the separate Ekaveerika tradition documented by National Sanskrit University. Mahur’s exact roof geometry, installed subsidiary images and original doorway lettering still require better references.

Current status is a playable procedural preview with 21 scenes and 409 mapped destinations, with five additional searchable records whose positions remain unverified. Ujjain has 16 named stops including the painted Sri Yantra, the twin deepastambhas, Karkoteshwar, the sunken Shakti Peeth and the covered baoli. Jajpur has 30 mapped stops including the east lion gate, Girija’s sanctuary, Nabhi Gaya, the recessed Ishaneshwara shrine, Bagalamukhi’s doorway and the two Deva Sabha halls. Kolhapur has 64 named destinations spanning the western timber hall, the three sanctums, the upper Matulinga shrine, the four gates and the named court bays. Madurai has 59 named stops. Its twin east-facing sanctuaries, inner prakaras, Golden Lily Tank, northeastern Thousand Pillar Hall and separate approach halls follow the archival plans and aerial imagery. Jwalamukhi has 18 named stops across the flame chamber and terraces. Sharada Peeth has eight stops around its roofless sanctuary and enclosure. Kamakhya has 20 stops in its main compound, and Srisailam has 45. The files under `research/2026-11-16/` record the earlier audit, and `godot/data/reference_notes.json` contains the sources and limits for current scenes.

## Run

- Latest Windows preview: `builds/windows/AshtaDashaShaktiPeetha.exe`, with `AshtaDashaShaktiPeetha.pck` beside it. The older reviewed build is retained separately.
- Original Gemini distribution retained in `builds/windows/`.
- Project: `godot/project.godot` (Godot4.7.1); Blender builders in `blender/` (Blender5.3).
- Desktop controls: WASD or arrow keys move, Space jump, Shift sprint, mouse look, Esc release/capture cursor, V first/third person, P prayer, K forward Pranam, F flowers, G bell, R aarti, T prasadam, C conch, N mantra, B sound, H heritage, M searchable shrine map/teleports, 1–5 time presets. Five selected shrine details offer narration in the existing project voice.

## What changed

Player now faces away from the rear camera, rests with relaxed arms, and joins palms only during P prayer. Walking limbs and safe step-up are implemented. Eighteen existing models rebuilt with corrected architectural dimensions, connected walls/tiers/stairs and exported stone detail. Specific cave/plateau/approach defects repaired. Renuka face-form and Shrinkhala uncertainty corrected. Searchable responsive menu, actual previews, model map and sourced main-deity heritage notes replace the earlier presentation. Scene loading, spawn handling, lighting, decorative collisions and release resource packaging improved.

## Validation and evidence

The Up arrow route tests cover Ujjain’s eastern approach and Jajpur’s main sanctuary approach, both Madurai sanctuary approaches, Jwalamukhi's flame chamber and stairs, Sharada's western ascent, Draksharamam's upper stair, Alampur's east gate to sanctum, and Kamakhya's western approach and cave floor. All four arrow bindings were checked separately. The general arrival probes cover about nine metres per site. Test scripts include `godot/scripts/test_player.gd`, `qa_worlds.gd`, `qa_routes.gd`, `qa_shrines.gd`, `verify_present_day_routes.gd`, `verify_presentation.gd` and `qa_release.gd`. Logs are in `output/review/`. Earlier independent model views are in `godot/screenshots/audit/`.

## Research and limits

The 51-page architecture and deity PDF and primary research files are under `research/2026-11-16/`. Main-murti uncertainties and reconstruction caveats ship in `godot/data/reference_notes.json`.

The playable collection covers the traditional eighteen names plus Kalighat, Madurai and Tuljapur. Pandua uses the minaret and mosque ruins from Archaeological Survey of India records. The historic Shrinkhala shrine's location remains unresolved. At Madurai the footprint, gate axes and eight named Ashta Shakti figures follow the published references. Exact installed deity finishes, lesser shrine positions, and the complete inventory of carvings, paintings and inscriptions still need further review across the collection.

Kolhapur's roof axis and footprint follow the Esri aerial. The lower and upper plans are based on Prabhudesai's field survey and the adjoining shrine bays follow the numbered precinct diagram. The metadata records documented inscriptions in the western approach, at Navagraha Mandapa and near the east gate. Installed secondary art, ceiling relief motifs, epigraphy and the exact north court levels need further field verification. Some mapped shrines are documented bays without a reproduced installed image.

Jajpur’s present compound uses a satellite-derived outline with an off-center main temple and four documented gates. The archaeological inventory guides the three-part main temple and dimensions and forms of Ishaneshwara, Baidyanatha and both linga halls. Field photographs guide the facing reliefs of Ekāpāda Bhairavī and Dvipāda Kālī on their shared plinth, and Dola Mandapa’s solid scalloped arch, stairs and four flanking figures. The fine carving and courtyard approaches remain approximate. The temple trust records five inscriptions. Their selected locations and stone forms are modeled with references in the heritage view. The exact scripts and installed surfaces still require epigraphic sources. Bagalamukhi’s model follows a photographed porch and doorway. The installed sacred image remains unverified.

Ujjain’s footprint follows the aerial photograph keyed to the temple’s actual location and its offset east gate. State tourism and dated photographs document the painted ceiling, separate sunken shrine and raised Karkoteshwar cell, while a separate photograph documents the baoli entrance and grille. The game tilts the camera for ceiling and recessed sacred forms. The 726 lamp cups model the district’s combined count with a representative tier pattern. The mural’s inscriptions and surrounding characters, the baoli pillar’s exact date and lettering, and individual forms in the shared triad remain under review.

Pithapuram’s east tank is sunken with walkable stone ghats and a photo-based Gayasura pavilion. The Puruhutika study carries the four attributes given by the National Sanskrit University. The map also identifies the Swayambhu Datta veranda, the seated Sripada figure documented in this compound and Rajarajeshwari in an eighth-day Dasara adornment. Their in-court footprints are approximate. The installed Swayambhu image, individual sanctuary wall reliefs and pavilion epigraphy remain unverified. The Sripada Srivallabha Mahasamsthanam has its own campus.

Draksharamam has 27 mapped destinations. Rama Rao’s survey and historic plates guide the two-tala Bhimeswara vimana, Manikyamba’s pierced gallery screen, the southwest miniature shrine, the lower east-porch lingas and the northeast Kala Bhairava shrine. His description of Manikyamba’s two hands and right-hand utpala guides the sculptural study, with shrine photographs guiding the adornment. Printed epigraphic editions are linked from the inscription entries. The east-court Sankaranarayana stop follows Ramesan’s account and the photographed naga-stone platform. It includes a walkable circuit around the intertwined trees, with studies of the linga and Vishnu image. The exact positions of the two lamp gifts of 1107 remain unverified.

The Trust and Odisha Endowment independently name Jupeshwara and Mrityunjayeshwara in Jajpur, whose positions are likewise unverified. A successful teleport establishes landing safety.

The Jagamohana hero stone now follows Mishra and Acharya’s 2017 photograph and Routray’s field measurements, with three registers and traces of the two incised lines from the trust’s close-up. The shrine details distinguish the two published readings. Exact letter forms and stone mounting remain approximate.

Simhadwara follows the district and field photographs of the covered passage, painted arch, carved jambs and lion-on-elephant guardians. The Bhikari Das record is above the passage and includes selected strokes from the Trust close-up. The external roof profile and complete Odia reading still require stronger evidence.

Biraja’s in-game darshan follows Krupasindhu Muduli’s photographed 10 June 2012 adornment. The photograph informs original 3D geometry for the silver crown, brocade, orange cloth and flower garlands. The adjacent blue-and-white tile portal follows the district photographic survey. The form below the textiles follows the temple trust’s iconographic study. The concealed original stone finish and exact portal measurements are unverified.

Alampur’s 2005 Jogulamba compound has nine mapped destinations. Aerial and ground photographs guide the sanctuary island, pool railings, dry east approach, flagstaff, covered passages and painted gopuram. Jogulamba’s current adorned study combines the headdress and drapery from a published darshan photograph with the temple authority and district descriptions of the sacred form. The historical census describes the Saptamatrikas and Veenapani Veerabhadra, whose sculptural studies appear in their approximate hall bays. The installed modern Chandi and Mundi figures, individual reliefs, gate lettering and exact subsidiary bays remain under review.

GitHub origin is configured. Publication uses a fresh `codex/publish-preview` source snapshot targeting remote `main`; earlier local history is retained on `codex/complex-shrines-navigation`. The old audio generator contained a hard-coded credential, removed from current source; never publish it through previous history. Credentials now come from the environment. Generated narration is local MP3; API credentials must never ship in the game. Builds and downloaded research media remain local.

Finished Gemini baseline sources/models/handoff are preserved in `output/review/gemini_baseline.zip`, with SHA256 manifest beside it. Do not revert unrelated user changes or generated research.
