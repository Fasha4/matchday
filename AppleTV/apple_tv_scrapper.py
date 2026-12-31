from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import datetime
import pytz
import pyperclip
from time import sleep

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_ROOT))

from common.config import load_config
from common.browser import create_driver
from common.models import create_match
from common.renderer import render_matches

tzWarsaw = pytz.timezone('Europe/Warsaw')

def getMatches(custom_date):

	driver = create_driver()

	url = "https://tv.apple.com/pl/collection/live/edt.col.6754a13a-c8e1-4a44-b2ea-0f257d32b815?ctx_cvs=edt.cvs.63b51506-dbce-42de-bff0-4a0b7a757f47&ctx_shelf=edt.shelf.66c8ce4b-897e-48e9-b42c-9b1b9ce6caea&ctx_brand=tvs.sbd.7000"

	try:
		driver.get(url)

		driver.find_element(By.TAG_NAME, 'footer').click() #in order to make the key END usable
		driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END)
		sleep(1)
		driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END)

		sleep(3)
		elements = driver.find_elements(By.XPATH, "//li[@data-testid='grid-item']")
		matches = []
		leagues = []

		for match in elements:

			if 'Final' in match.text:
				continue

			if ' vs. ' not in match.text: continue
			home, away = match.find_element(By.CSS_SELECTOR, ".title").text.split(' vs. ')
			league = "MLS"

			link = match.find_element(By.TAG_NAME, "a").get_attribute("href")
			timedate = match.find_element(By.TAG_NAME, 'time').get_attribute("datetime")
			timedate_str = pytz.utc.localize(datetime.datetime.strptime(timedate, '%Y-%m-%dT%H:%M:%S.000Z')).astimezone(tzWarsaw)
			time = timedate_str.strftime('%H:%M')

			if timedate_str < tzWarsaw.localize(datetime.datetime.fromisoformat(custom_date)):
				continue
			elif timedate_str >= tzWarsaw.localize(datetime.datetime.fromisoformat(custom_date)) + datetime.timedelta(days=1):
				break

			if league not in leagues:
				leagues.append(league)

			match = create_match(
				home=home,
				away=away,
				time=time,
				league=league,
				link=link
				)

			matches.append(match)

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
						'link': match["link"]
						})
			games.append(league)

		return games

	finally:
		driver.quit()

def show(matches, date):
	config = load_config(__file__)
	output = render_matches(matches, date, config, "name_apple", channel_name="AppleTV")
	pyperclip.copy(output)


if __name__ == '__main__':
	date = input("Podaj datę (YYYY-MM-DD):")
	matches = getMatches(date)
	show(matches, date)
	print("Rozpiska została skopiowana do schowka")
	input()
