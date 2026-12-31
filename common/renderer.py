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

		output += f'# {new_league["name_matchday"].upper()}\n'

		for match in league["matches"]:
			home = match["home"]
			away = match["away"]
			output += match["time"]
			output += " | "
			output += f'{home.upper()} - {away.upper()}'
			output += " | "

			if use_match_channel:
				output += match["channel"]
			elif channel_name:
				output += channel_name

			output += " | "
			if new_league["lang"]:
				output += new_league["lang"]
			else:
				output += "brak"

			if "link" in match and match["link"]:
				output += " | "
				output += match["link"]

			output += '\n'

	return output