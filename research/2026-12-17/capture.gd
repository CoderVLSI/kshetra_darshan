extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	root.size = Vector2i(960, 600)
	var gm = root.get_node("GameManager")
	gm.mobile_mode = true
	var args := OS.get_cmdline_user_args()
	var tag := "ritual"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://../output/review"))
	print("Audio output ", AudioServer.get_driver_name())
	AudioServer.set_bus_mute(0, true)
	for id in gm.temples:
		var record = gm.reference_notes.get(id, {})
		if not record.get("stotram_order") or (args.size()>0 and not id in args):
			continue
		gm.current_temple_id = id
		var world = load("res://scenes/temple_world.tscn").instantiate()
		root.add_child(world)
		current_scene = world
		var reg = world.shrine_registry
		while not reg.is_ready:
			await physics_frame
		for frame in range(50):
			await physics_frame
		await capture(tag+"_"+id+"_arrival")
		var bounds := AABB(world.player.global_position,Vector3.ZERO)
		for place in reg.get_destinations():
			if place.available:
				bounds=bounds.expand(place.target)
		var overhead:=Camera3D.new()
		world.add_child(overhead)
		overhead.projection=Camera3D.PROJECTION_ORTHOGONAL
		overhead.size=maxf(35,maxf(bounds.size.z+25,bounds.size.x*.65+21)*1.23)
		overhead.global_position=bounds.get_center()+Vector3(0,138,28)
		overhead.look_at(bounds.get_center())
		overhead.current=true
		world.hud.hide()
		await capture(tag+"_"+id+"_sky")
		world.hud.show()
		world.player.camera.current=true
		overhead.free()
		var targets = ["main","mahakali","sanctuary","north_siddha_panel","east_siddha_panel","vimana_north_reliefs","vimana_south_reliefs","pandua_minar"]
		if id=="jajpur_biraja":
			targets.append_array(["mahavidya_door","kapalabhairava","mahamaya"])
		if id == "lanka_shankari":
			targets.append_array(["rear_cradle_offerings","koneswaram"])
		if id == "kanchipuram_kamakshi":
			targets.append_array(["ninran_irundan_kidanthan","kalvar_perumal","arupa_lakshmi"])
		var specific = {
			"kamakhya":["tara_gateway","tara_shelter","lakshmi_mandapa","saraswati_mandapa","saraswati_bhoga","sadasiva_bhoga","koch_inscription","ahom_inscription","kameshwari","kameshwara"],
			"kashi_vishalakshi":["mir_ghat_gateway","nagarathar_inscription","ganapati","adi_shankaracharya"],
			"kolhapur_mahalakshmi":["ravalnath","gowri_shankar","umashankar","vijay","bharata","shatrughna","gurudev_datta","swami_samarth","maruti","gajanan_maharaj","lakshmi_narayana","mahishasuramardini","tulja_bhavani","ekamukhi_datta","katyayani","vitthal_rakhmai","gajalakshmi","jay","saraswati","krushna","shankaracharya","rama_panchayatana","dashavatara","khandoba","nagai","niranjan_samadhi","kala_bhairava","shakambhari","shani_maruti","east_shani","nagmandir"],
			"draksharama_manikyamba":["lakshmi_narayana","kumara_group","virabhadra","nataraja","brahma","mahishasuramardini","saptamatrikas","dikpalakas","dakshinamurti","kala_bhairava","vatuka_bhairava"],
			"kanchipuram_kamakshi":["ayyappan"],
			"alampur_jogulamba":["chandi","mundi","saptamatrika","veenapani_veerabhadra"],
			"srisailam_bhramaramba":["sudarshana_veerabhadra","kumara"],
			"gaya_mangalagauri":["kali","durga"],
			"jwalamukhi_vaishnavi":["gorakh_dibbi","radha_krishna","shiva_shakti","shaiya_bhawan","charan_paduka","yogini_kund","akbar_chhatra","silver_door"],
			"prayag_madhaveswari":["shiva_image"],
		}
		targets.append_array(specific.get(id,[]))
		for item in reg.get_destinations():
			if item.id in targets and item.available and reg.teleport_to(item.id):
				await capture(tag+"_"+id+"_"+item.id)
				print("Captured ", id," ",item.id, " ",world.player.global_position, " target ",item.target)
		current_scene = null
		world.queue_free()
		await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	print("DONE captures")
	quit()

func capture(label:String) -> void:
	var out := ProjectSettings.globalize_path("res://../output/review/" + label + ".png")
	for i in range(7):
		await physics_frame
	await RenderingServer.frame_post_draw
	var error := root.get_texture().get_image().save_png(out)
	if error != OK:
		push_error("Could not save " + out)
		quit(1)
