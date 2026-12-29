# Kamakhya, Kashi and Trincomalee

The game scale and positions of individual carvings are estimates. The working files under `output/review` include the ground and overhead views used to check them. These files stay local.

## Kamakhya

I compared the [aerial photographs](https://www.guwahatiplus.com/guwahati/aerial-view-captures-captivating-images-of-kamakhya-temple-during-ambubachi-2025) and the plan sequence in the [IIT Guwahati survey](https://gyan.iitg.ac.in/server/api/core/bitstreams/4d9fa9b7-5c27-4b88-8662-f9052d4a2567/content#page=115) with the previous sky view. The aerial supports the sequence of roofs. Most of the new evidence concerns the contents of those spaces.

| Survey evidence | Model decision |
| --- | --- |
| pp. 147–148, fig. 80 | Remove the detached Chamunda panels CL1 and CR1 from the court. They belong to the separate Kedareswara compound. Retain the distinct worship location in Pancharatna. |
| pp. 153–154, fig. 83b–c | Add two Tara reliefs. The back of the western gateway has a seated figure. The southern pilgrim shelter has a broken figure with a fragmentary pedestal. Neither represents the separate hill shrine. |
| p. 154, fig. 84b | Add the four-armed Lakshmi to an exterior mandapa bay. |
| p. 155, fig. 85 | Add the smaller vina-bearing Saraswati outside and the larger red figure inside the Bhogamandapa. |
| pp. 159–160, fig. 91b | Add the three-headed, ten-armed Sadashiva inside the Bhogamandapa. The bow and sword are discernible. Other objects remain unresolved. |

The [architecture account](https://kamakhya.org/architecture-aesthetics/) identifies two movable images on the Chalanta throne. [Brandy Williams](https://brandywilliamsauthor.com/wp-content/uploads/2022/09/A-Visit-to-Kamakhya.pdf) saw a mound of flowers there. Her photograph on p. 17 shows a separate relief outdoors. The game shows the two processional studies beneath garlands and loose flowers, retaining the rock and water in the cave. The visible faces, poses and metalwork remain illustrative.

The [Natmandir record in figure 19a](https://gyan.iitg.ac.in/server/api/core/bitstreams/4d9fa9b7-5c27-4b88-8662-f9052d4a2567/content#page=98) is the tall stone on the **left**. The right example belongs to another temple. The mesh encodes visible strokes in the letter field. Glare, missing cuts and noise prevent a diplomatic transcription. The Koch panel uses the first printed reading from the [1840 Journal of the Asiatic Society of Bengal, p. 781](https://upload.wikimedia.org/wikipedia/commons/0/0b/Journal_of_the_Asiatic_Society_of_Bengal_Vol_9_Part_2.pdf#page=179). It is labeled as an edition. Its letter shapes and line breaks belong to that publication.

`read_strokes.py` records the observed spans as pairs of horizontal coordinates. The Blender builder converts each span to a small surface. The two committed span files are enough to reproduce the model. The optional analysis script uses `jasb1840.pdf` and the left field of the embedded figure in `plate_97_1.jpg` under `output/review`.

## Kashi

The archived street photographs, especially `kashi_walk_02.jpg`, show rose pendent ornaments, a painted leaf border and a receding gold overdoor. The previous entrance flattened these into a few bands. The revised portal includes ribbed leaves, rosettes, bud clusters, and finer lion relief. Ganapati and the teacher study now turn towards the visitor in the inner circuit. The [field survey](https://www.vkm.ac.in/uploads/academics/emagazine/thati%203.pdf#page=78) and [dense Mir Ghat block](https://www.arcgis.com/apps/mapviewer/index.html?center=83.011901,25.309963&level=19&basemap=satellite) constrain the context. The aerial does not resolve internal room dimensions. The [Tamil wall record](https://commons.wikimedia.org/wiki/File:காசி_விசாலாட்சி_கோயில்_கல்வெட்டு.jpg) retains its existing attribution in the Blender references directory.

## Trincomalee

The satellite view `koneswaram_aerial.jpg` shows a wooded western edge and a rectangular roof, with a clear approach to the gateway. The earlier model showed very few trees. The revised canopy follows the western and rear flanks, leaving the approach and the [eastern cliff circuit](https://independent-travellers.com/sri_lanka/trincomalee/koneswaram_temple/) open. The [photographed entrance](https://alt.army.lk/sfhqeast/sites/all/themes/bootstrap/common/images/Tourist-Guid-Book.pdf#page=78) informs the repeated reliefs and mouldings. Roof seams, tree spacing and miniature details are estimates. The ancient Shankari image and the locations of the two epigraphic records remain unresolved.
