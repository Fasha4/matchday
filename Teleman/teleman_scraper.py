from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import ElementClickInterceptedException, ElementNotInteractableException, NoSuchElementException, TimeoutException, WebDriverException
from datetime import datetime, timedelta
import json
import pyperclip

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_ROOT))

from common.config import load_config
from common.browser import create_driver
from common.models import create_match
from common.renderer import render_matches

def getMatches(custom_date):
	driver = create_driver()

	url = "https://www.teleman.pl/sport/pilka-nozna?live=1&stations=all"

	try:
		driver.get(url)

		wait = WebDriverWait(driver, 10)

		today = datetime.fromisoformat(custom_date)

		cookies = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".fc-button.fc-cta-consent.fc-primary-button")))
		cookies.click()

		months_translate = {'stycznia': '1', 'lutego': '2', 'marca': '3', 'kwietnia': '4', 'maja': '5', 'czerwca': '6',
			'lipca': '7', 'sierpnia': '8', 'września': '9', 'października': '10', 'listopada': '11', 'grudnia': '12'}

		matches = []
		leagues = []

		while True:

			broadcasts = driver.find_elements(By.TAG_NAME, "tr")

			for broadcast in broadcasts:
				details = broadcast.find_elements(By.TAG_NAME, "td")
				if not details:
					continue

				# print(details[3].text)
				date = details[0].text.split(', ')[-1].split('na ')[-1]
				time = (datetime.strptime(details[1].text, "%H:%M") + timedelta(minutes=5)).strftime("%H:%M")
				for x,y in months_translate.items():
					date = date.replace(x,y)

				now = datetime.now()
				if now.month == 12 and date.split()[-1] == '1':
					now += timedelta(weeks=20)
				date += ' ' + str(now.year)
				date = datetime.strptime(date + ", " + time, "%d %m %Y, %H:%M")

				if date < today + timedelta(hours=6):
					continue
				elif date >= today + timedelta(days=1, hours=6):
					break

				channel = details[2].text
				if ' \n' not in details[3].text: continue
				league, game = details[3].text.split(' \n')

				if not ' - ' in game:
					continue

				league = league.split('Piłka nożna: ')[-1]
				home, away = game.split(': ')[-1].split(' - ')

				if league not in leagues:
					leagues.append(league)

				match = create_match(
					home=home,
					away=away,
					time=time,
					league=league,
					channel=channel
					)

				matches.append(match)

			if date >= today + timedelta(days=1, hours=6):
				break

			nextBtn = wait.until(EC.element_to_be_clickable((By.XPATH, './/span[@class="next"]')))
			nextBtn.click()

		games = []

		for event in leagues:
			league = {
				'name': event,
				'matches': []
				}

			for match in matches:
				if match["league"] == event:
					league["matches"].append({
						'home': match["home"],
						'away': match["away"],
						'time': match["time"],
						'channel': match["channel"]
						})
			games.append(league)

		games = reduce_channels(games)

		return games

	finally:
		driver.quit()


def reduce_channels(games):

	for league in games:
		i = 0
		prev_home, prev_away, prev_time, prev_channel = '', '', '', ''
		to_delete = []
		league["matches"] = sorted(league["matches"], key=lambda d: (d["time"], d["channel"]))
		for match in league["matches"]:
			if match["home"] == prev_home and match["away"] == prev_away and match["time"] == prev_time:
				match["channel"] = prev_channel + ', ' + match["channel"]
				to_delete.append(i-1)
				prev_home, prev_away, prev_time, prev_channel = match["home"], match["away"], match["time"], match["channel"]

			prev_home, prev_away, prev_time, prev_channel = match["home"], match["away"], match["time"], match["channel"]

			i += 1
		if to_delete:
			for item in reversed(to_delete):
				league["matches"].pop(item)

	return games


def show(matches, date):
	config = load_config(__file__)
	output = render_matches(matches, date, config, "name_teleman")
	pyperclip.copy(output)


if __name__ == '__main__':
	date = input("Podaj datę (YYYY-MM-DD):")
	matches = getMatches(date)
	show(matches, date)
	print("Rozpiska została skopiowana do schowka")
	input()