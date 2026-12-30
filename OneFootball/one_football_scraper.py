from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import ElementClickInterceptedException, ElementNotInteractableException, NoSuchElementException, TimeoutException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager
from datetime import datetime, timedelta
from time import sleep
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

	global driver
	driver = create_driver()

	url = "https://onefootball.com/en/matches?date=" + custom_date + "&only_watchable=true"

	try:
		goToNewSite(url)

		elements = driver.find_elements(By.CSS_SELECTOR, ".xpaLayoutContainerFullWidth--matchCardsList")

		matches = []
		leagues = []

		try:
			matches, leagues = getDayInfo(elements, matches, leagues, 'gt')
		except TimeoutException:
			print("[INFO] Brak meczów dnia", custom_date)
		except Exception as e:
			print(e)

		try:
			tomorrow = datetime.fromisoformat(custom_date) + timedelta(days=1)
			url = "https://onefootball.com/en/matches?date=" + str(tomorrow.date()) + "&only_watchable=true"
			goToNewSite(url)

			elements = driver.find_elements(By.CSS_SELECTOR, ".xpaLayoutContainerFullWidth--matchCardsList")
			matches, leagues = getDayInfo(elements, matches, leagues, 'lt')
		except NoSuchElementException:
			print("[INFO] Brak meczów dnia", str(tomorrow.date()))
		except Exception as e:
			print(e)

		driver.quit()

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


# limit: gt -> >= 6:00, lt -> < 6:00
def getDayInfo(elements, matches, leagues, limit):
	for country in elements:
		broadcasts = country.find_elements(By.CSS_SELECTOR, ".G0vUha_matchCard")
		league = country.find_element(By.CSS_SELECTOR, ".title-6-bold._99fEwq_leftAlign").text
		for broadcast in broadcasts:
			home = broadcast.find_elements(By.CSS_SELECTOR, '.mEozLq_simpleMatchCardTeam__name')[0].text
			away = broadcast.find_elements(By.CSS_SELECTOR, '.mEozLq_simpleMatchCardTeam__name')[1].text
			try:
				time = broadcast.find_element(By.CSS_SELECTOR, '.hgqd8a_simpleMatchCard__infoMessage.title-8-medium').text
			except Exception as e:
				print(e)
				time = 'brak'
				continue
			link = broadcast.get_attribute("href")

			match = create_match(
				home=home,
				away=away,
				time=time,
				league=league,
				link=link
				)

			if (limit == 'lt' and int(time.split(':')[0]) < 6) or (limit == 'gt' and int(time.split(':')[0]) >= 6):
				if league not in leagues:
					leagues.append(league)

				matches.append(match)

	return matches, leagues


def goToNewSite(url):
	driver.get(url)

	driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END)
	sleep(3)


def show(matches):
	config = load_config(__file__)
	output = render_matches(matches, date, config, "name_onefoot", channel_name="OneFootball")
	pyperclip.copy(output)


if __name__ == '__main__':
	date = input("Podaj datę (YYYY-MM-DD):")
	matches = getMatches(date)
	show(matches)
	print("Rozpiska została skopiowana do schowka")
	input()