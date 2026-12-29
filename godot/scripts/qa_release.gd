extends SceneTree
var failures: Array[String] = []

func check(condition: bool, message: String) -> void:
	if not condition:
		failures.append(message)
		push_error(message)

# Run externally against the exported PCK from the build directory. No editor
# cache or project source files are required by the loaded game resources.
func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var gm = root.get_node("GameManager")
	check(gm.temples.size() == 21, "Expected traditional eighteen plus three additional destinations")
	check(gm.reference_notes.size() == 21, "Reference JSON must ship in the PCK")
	var narration_file = FileAccess.open("res://data/narration_manifest.json",FileAccess.READ)
	check(narration_file != null, "Narration manifest must ship")
	if narration_file:
		var narration = JSON.parse_string(narration_file.get_as_text())
		for item in narration.get("items", []):
			var audio = load(item.path) as AudioStream
			check(audio != null and audio.get_length() > 5, "Missing or truncated guide audio " + str(item.id))
	for id in gm.temples:
		check(ResourceLoader.exists("res://assets/models/%s_kshetra_full.glb" % id), "Missing exported model " + id)
		check(FileAccess.file_exists("res://data/%s_heritage.json" % id), "Missing heritage JSON " + id)
	gm.current_temple_id = "srisailam_bhramaramba"
	var world = load("res://scenes/temple_world.tscn").instantiate()
	root.add_child(world)
	current_scene = world
	var player = world.get_node("Player")
	for frame in range(45):
		await physics_frame
	check(player.is_on_floor(), "Release player must settle on a floor")
	check(player.prayer_blend < .01, "Release player must spawn with relaxed arms")
	check(player.arm_joints.size() == 2, "Articulated player must ship in the pack")
	check(world.shrine_registry.is_ready, "Release shrine registry must populate")
	var srisailam_destinations: Array = world.shrine_registry.get_destinations()
	check(srisailam_destinations.size() == 47, "Release shrine catalogue must populate all 47 Srisailam destinations")
	for destination in srisailam_destinations:
		check(destination.available, "Release destination must have a landing: " + str(destination.id))
		check(destination.placement_status == "existing_model_anchor", "Srisailam destinations must have authored anchors: " + str(destination.id))
	gm.trigger_seva("prayer")
	for frame in range(30):
		await physics_frame
	check(player.prayer_blend > .95, "Prayer must animate in the release")
	current_scene = null
	world.free()
	await process_frame
	for site in [
		{"id": "kamakhya", "destinations": 24, "label": "Kamakhya"},
		{"id": "kashi_vishalakshi", "destinations": 11, "label": "Kashi"},
		{"id": "madurai_meenakshi", "destinations": 59, "label": "Madurai"},
		{"id": "kolhapur_mahalakshmi", "destinations": 64, "label": "Kolhapur"},
		{"id": "jajpur_biraja", "destinations": 32, "label": "Biraja",
			"unverified": ["jupesvara", "mrityunjayesvara"]},
		{"id": "ujjain_mahakali", "destinations": 16, "label": "Harsiddhi"},
		{"id": "alampur_jogulamba", "destinations": 9, "label": "Jogulamba"},
		{"id": "lanka_shankari", "destinations": 30, "label": "Koneswaram",
			"unverified": ["koneswaram_old_pillar", "koneswaram_rock_cave"]},
		{"id": "mahur_renuka", "destinations": 4, "label": "Mahur"},
		{"id": "pradyumna_shrinkhala", "destinations": 6, "label": "Pandua"},
		{"id": "kanchipuram_kamakshi", "destinations": 22, "label": "Kanchi",
			"unverified": ["kamakoti_peetham_records"]},
		{"id": "draksharama_manikyamba", "destinations": 28, "label": "Draksharamam",
			"unverified": ["kulottunga_lamp_inscriptions"]},
		{"id": "pithapuram_puruhutika", "destinations": 9, "label": "Pada Gaya"}
	]:
		gm.current_temple_id = site.id
		var temple = load("res://scenes/temple_world.tscn").instantiate()
		root.add_child(temple)
		current_scene = temple
		for frame in range(120):
			await physics_frame
			if temple.shrine_registry.is_ready:
				break
		check(temple.shrine_registry.is_ready, "Release %s registry must populate" % site.label)
		var destinations: Array = temple.shrine_registry.get_destinations()
		check(destinations.size() == site.destinations,
			"Release must include all %d %s destinations" % [site.destinations, site.label])
		for destination in destinations:
			if destination.id in site.get("unverified", []):
				check(not destination.available and destination.placement_status == "location_unverified",
					"%s location still needs source evidence: %s" % [site.label, destination.id])
				continue
			check(destination.available, "%s destination needs a landing: %s" % [site.label, destination.id])
			check(destination.placement_status == "existing_model_anchor",
				"%s destination needs an authored shrine anchor: %s" % [site.label, destination.id])
		if site.id == "kamakhya":
			var model := temple.get_node("TempleModelHolder") as Node3D
			check(model.find_child("Chamunda_Courtyard_North_Anchor", true, false) == null, "Kedareswara panels must stay outside the main precinct")
			for stone in ["Koch_Reconstruction", "Ahom_Dedication"]:
				check(model.find_child(stone + "_Epigraphic_Strokes*", true, false) is MeshInstance3D, "Missing inscription study " + stone)
			for visit in ["kameshwari", "kameshwara", "tara_gateway", "tara_shelter", "lakshmi_mandapa", "saraswati_mandapa", "saraswati_bhoga", "sadasiva_bhoga", "koch_inscription", "ahom_inscription"]:
				check(temple.shrine_registry.teleport_to(visit) and temple.player.viewing_shrine, "Kamakhya relief or inscription view missing " + visit)
		if site.id == "kolhapur_mahalakshmi":
			var model := temple.get_node("TempleModelHolder") as Node3D
			for bay in ["bharata", "mahakali", "gajalakshmi", "vitthal_rakhmai", "nagmandir", "dashavatara", "rama_panchayatana", "niranjan_samadhi"]:
				check(model.find_child("RenderOnly_Kolhapur_Study_" + bay, true, false) is MeshInstance3D, "Missing named Kolhapur bay " + bay)
			check(temple.shrine_registry.teleport_to("bharata"), "Bharata landing missing")
			var bharata := model.find_child("Kolhapur_bharata", true, false) as Node3D
			var mahakali := model.find_child("Kolhapur_mahakali", true, false) as Node3D
			check(bharata != null and mahakali != null and
				temple.player.global_position.distance_to(mahakali.global_position) < bharata.global_position.distance_to(mahakali.global_position),
				"Bharata must be viewed from inside the Mahakali hall")
		if site.id == "ujjain_mahakali":
			check(temple.shrine_registry.teleport_to("sri_yantra"), "Harsiddhi Sri Yantra must be a map destination")
			check(temple.player.pitch_angle > .30, "The camera must look up at Harsiddhi's Sri Yantra")
		if site.id == "mahur_renuka":
			check(temple.shrine_registry.teleport_to("main"), "Renuka darshan must be a map destination")
			var landing := Basis(Vector3.UP, deg_to_rad(27.0)) * Vector3(temple.player.global_position)
			check(landing.z > -1.71, "Renuka darshan must land outside the sanctum threshold")
		if site.id == "kanchipuram_kamakshi":
			var model := temple.get_node("TempleModelHolder") as Node3D
			for artwork in ["Vasantha_Ramayana_Standing_Carving", "Vasantha_Ramayana_Group_Carving",
					"Vasantha_Ramayana_Seated_Carving", "Vasantha_Ramayana_Frieze_Carving",
					"Vasantha_Amai_Tortoise", "Adi_Shankara_Sanctum_Study"]:
				check(model.find_child(artwork, true, false) is MeshInstance3D, "Missing Kanchi sculpture " + artwork)
			check(temple.shrine_registry.teleport_to("vasantha_ramayana"), "Kanchi reliefs need a map landing")
			check(absf(temple.player.global_position.y - .64) < .15, "Kanchi reliefs need a raised terrace landing")
		if site.id == "pradyumna_shrinkhala":
			var model := temple.get_node("TempleModelHolder") as Node3D
			check(model.find_child("Pandua_Minar_Restored_Crown", true, false) is MeshInstance3D,
				"Pandua must include the repaired minaret crown")
			check(model.find_child("Bari_Masjid_Mimbar_Canopy", true, false) is MeshInstance3D,
				"Pandua must include the carved mimbar")
			check(temple.shrine_registry.teleport_to("carved_mimbar"), "Pandua mimbar needs a viewing stop")
			var pin := model.find_child("Bari_Masjid_Mimbar_Landing", true, false) as Node3D
			check(pin != null and temple.player.global_position.distance_to(pin.global_position) < .20,
				"Pandua mimbar must use the viewing stop across the aisle")
		if site.id == "pithapuram_puruhutika":
			var model := temple.get_node("TempleModelHolder") as Node3D
			for artwork in ["Pada_Gaya_Dattatreya_Devotional_Study", "Pada_Gaya_Sripada_Seated_Study",
					"Pada_Gaya_Rajarajeshwari_Dasara_Study"]:
				check(model.find_child(artwork, true, false) is MeshInstance3D,
					"Missing Pada Gaya sculpture " + artwork)
		if site.id == "draksharama_manikyamba":
			var model := temple.get_node("TempleModelHolder") as Node3D
			# A safe teleport can still look along a row of figures edge-on.
			for bay in ["Vatuka_Bhairava", "Kumara_Group", "Saptamatrikas"]:
				var center := model.find_child(bay + "_Anchor", true, false) as Node3D
				var front := model.find_child(bay + "_Gallery_Landing", true, false) as Node3D
				check(center != null and front != null, "Missing gallery marks for " + bay)
				if not center or not front:
					continue
				check(temple.shrine_registry.teleport_to(bay.to_lower()) and temple.player.viewing_shrine,
					"Missing gallery view for " + bay)
				var axis := (front.global_position - center.global_position) * Vector3(1, 0, 1)
				var actual: Vector3 = (temple.player.global_position - center.global_position) * Vector3(1, 0, 1)
				check(axis.normalized().dot(actual.normalized()) > .9, "Sideways gallery view for " + bay)
			for node in ["Sankaranarayana_Intertwined_Trunks", "Sankaranarayana_Vishnu_Study",
					"Sankaranarayana_Naga_Reliefs_OrnamentDetail", "Sankaranarayana_Shiva_Linga"]:
				check(model.find_child(node, true, false) != null, "Missing Sankaranarayana object " + node)
			check(temple.shrine_registry.teleport_to("sankaranarayana"), "Draksharamam tree court needs a map landing")
			var pin := model.find_child("Sankaranarayana_Landing", true, false) as Node3D
			check(pin != null and temple.player.global_position.distance_to(pin.global_position) < .22,
				"Sankaranarayana viewing stop must use the paved circuit")
		current_scene = null
		temple.free()
		await process_frame
	OS.delay_msec(80)
	await process_frame
	print("RELEASE_CHECK: ", failures.size(), " failures; 21 models, 21 reference records, 21 heritage files, grounded player, neutral/prayer poses")
	quit(0 if failures.is_empty() else 1)
