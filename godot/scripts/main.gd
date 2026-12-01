extends SceneTree

## Main Script
## Handles --qa-smoke structural checks of the playable GLB collection.
## and normal startup routing to main_menu.tscn.

const TEMPLE_IDS: Array[String] = [
	"draksharama_manikyamba",
	"jwalamukhi_vaishnavi",
	"kashmir_sharada",
	"kamakhya",
	"kalighat",
	"kashi_vishalakshi",
	"kanchipuram_kamakshi",
	"madurai_meenakshi",
	"mysore_chamundeshwari",
	"kolhapur_mahalakshmi",
	"tuljapur_bhavani",
	"mahur_renuka",
	"alampur_jogulamba",
	"srisailam_bhramaramba",
	"pithapuram_puruhutika",
	"jajpur_biraja",
	"ujjain_mahakali",
	"prayag_madhaveswari",
	"gaya_mangalagauri",
	"pradyumna_shrinkhala",
	"lanka_shankari"
]

func _init() -> void:
	var args = OS.get_cmdline_args()
	var user_args = OS.get_cmdline_user_args()
	var is_smoke: bool = false
	
	for a in args:
		if a == "--qa-smoke":
			is_smoke = true
	for a in user_args:
		if a == "--qa-smoke":
			is_smoke = true
	
	if is_smoke:
		quit(run_qa_smoke())
	else:
		change_scene_to_file("res://scenes/main_menu.tscn")

func run_qa_smoke() -> int:
	var catalog: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://data/shrine_catalog.json"))
	if not catalog is Dictionary or not catalog.get("temples") is Dictionary:
		push_error("Could not read the shrine catalog for model checks.")
		return 1
	print("==================================================")
	print("  ASHTA DASHA MAHA SHAKTI PEETHA - QA SMOKE TEST  ")
	print("==================================================")
	print("Verifying %d playable GLB models in res://assets/models/ ...\n" % TEMPLE_IDS.size())
	
	var pass_count: int = 0
	var fail_count: int = 0
	
	for id in TEMPLE_IDS:
		var glb_rel_path = "res://assets/models/%s_kshetra_full.glb" % id
		var glb_abs_path = ProjectSettings.globalize_path(glb_rel_path)
		
		# Check existence
		if not FileAccess.file_exists(glb_rel_path) and not FileAccess.file_exists(glb_abs_path):
			print("[FAIL] %s: GLB file not found at %s" % [id, glb_rel_path])
			fail_count += 1
			continue
		
		var target_path = glb_rel_path if FileAccess.file_exists(glb_rel_path) else glb_abs_path
		
		# Load GLTF scene
		var gltf = GLTFDocument.new()
		var state = GLTFState.new()
		var err = gltf.append_from_file(target_path, state)
		if err != OK:
			print("[FAIL] %s: GLTF parse error code %d" % [id, err])
			fail_count += 1
			continue
		
		var root_node = gltf.generate_scene(state)
		if root_node == null:
			print("[FAIL] %s: generate_scene returned null" % id)
			fail_count += 1
			continue
		var entries: Array = catalog["temples"].get(id, {}).get("shrines", [])
		var missing: Array[String] = []
		if _find_node_fuzzy(root_node, "Spawn") == null:
			missing.append("Spawn")
		if entries.is_empty():
			missing.append("shrine catalog entry")
		for entry in entries:
			for key in ["model_anchor", "landing_anchor", "placement_mesh"]:
				var node_name := str(entry.get(key, ""))
				if not node_name.is_empty() and root_node.find_child(node_name, true, false) == null:
					missing.append(node_name)

		if missing.is_empty():
			print("[PASS] %s: spawn and catalogued model nodes found" % id)
			pass_count += 1
		else:
			print("[FAIL] %s: missing catalogued nodes [%s]" % [id, ", ".join(missing)])
			fail_count += 1
		
		root_node.free()
	
	print("\n==================================================")
	print("QA Smoke Test Completed: %d PASS, %d FAIL / %d Total" % [pass_count, fail_count, TEMPLE_IDS.size()])
	print("==================================================")
	return 1 if fail_count > 0 else 0

func _find_node_fuzzy(root: Node, search_text: String) -> Node:
	if root == null:
		return null
	var lower_search = search_text.to_lower()
	if lower_search in root.name.to_lower():
		return root
	for child in root.get_children():
		var found = _find_node_fuzzy(child, search_text)
		if found != null:
			return found
	return null
