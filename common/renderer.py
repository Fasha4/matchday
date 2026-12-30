from common.dates import is_next_day

def render_matches(
	matches,
	date,
	config,
	source_key,
	channel_name=None,
	use_match_channel=False):

	output = ''

	sort = [x[source_key] for x in config["leagues"]]

	for league in matches:
		if league['name'] not in sort:
			print("Dodaj", league['name'], "do configa")

	matches = [league for league in matches if league['name'] in sort]

	matches = sorted(matches, key=lambda x: sort.index(x["name"]))

	for league in matches:
		new_league = next((item for item in config["leagues"] if item[source_key] == league["name"]), None)

		if not new_league["show"]:
			continue

		output += f'<img class="aligncenter wp-image-{new_league["wp_img"]} src="{new_league["img"]}" alt="" width="{new_league["img_w"]}" height="{new_league["img_h"]}" />\n'
		output += f'<h2 style="text-align: center;"><span style="font-size: 18pt;"><strong>{new_league["name_matchday"].upper()}</strong></span></h2>\n'

		add_comm = False
		day_info = ""

		for match in league["matches"]:
			home = match["home"]
			away = match["away"]
			output += match["time"]

			if not add_comm:
				add_comm, day_info = is_next_day(match["time"], date)
			if add_comm:
				output += "*"

			output += f' - <strong>{home.upper()} - {away.upper()}</strong>\n'
			output += f'<span style="font-size: 10pt;"><img class="emoji" role="img" draggable="false" src="https://s.w.org/images/core/emoji/14.0.0/svg/1f4fa.svg" alt="📺" /> '

			if use_match_channel:
				output += match["channel"] + '\n'
			elif channel_name:
				output += f'<a href="{match['link']}" target="_blank" rel="noopener">{channel_name}</a> '

			output += f'<img class="emoji" role="img" draggable="false" src="https://s.w.org/images/core/emoji/14.0.0/svg/1f399.svg" alt="🎙" width="16" height="16" /> {new_league["lang"]}</span>\n'
			output += '\n'

			if add_comm:
				output += f'<span style="font-size: 10pt;"><em>*W nocy z {day_info}</em></span>\n'
			if new_league["comm"]:
				output += f'<span style="font-size: 10pt;"><em>{new_league["comm"]}</em></span>\n\n'

		output += '<hr />\n'

	return output