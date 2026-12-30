from selenium.webdriver.common.by import By
from selenium.webdriver.common.actions.wheel_input import ScrollOrigin
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from datetime import datetime, timedelta
import json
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

def getMatches(custom_date):

	global driver
	driver = create_driver()

	url = "https://www.dazn.com/en-PL/competition/Competition:50kvbmxi5r9amj2e39hznggqj?tab=schedule"

	try:
		driver.get(url)

		global wait
		wait = WebDriverWait(driver, 90)

		cookies = wait.until(EC.element_to_be_clickable((By.ID, "onetrust-reject-all-handler")))
		cookies.click()

		matches = []
		leagues = []

		try:
			day = wait.until(EC.element_to_be_clickable((By.XPATH, './/div[@title="' + custom_date + '"]')))
			sleep(3)
			day.click()
			matches, leagues = getDayInfo(matches, leagues, 'gt')
		except TimeoutException:
			print("[INFO] Brak meczów dnia", custom_date)

		try:
			tomorrow = datetime.fromisoformat(custom_date) + timedelta(days=1)
			next_day = driver.find_element(By.XPATH, './/div[@title="' + str(tomorrow.date()) + '"]')
			next_day.click()
			matches, leagues = getDayInfo(matches, leagues, 'lt')
		except NoSuchElementException:
			print("[INFO] Brak meczów dnia", str(tomorrow.date()))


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
						})
			games.append(league)

		return games

	finally:
		driver.quit()


# limit: gt -> >= 6:00, lt -> < 6:00
def getDayInfo(matches, leagues, limit):
	wait.until(EC.visibility_of_element_located((By.TAG_NAME, 'article')))
	broadcasts = driver.find_elements(By.TAG_NAME, 'article')

	for broadcast in broadcasts:
		try:
			time = broadcast.find_element(By.CSS_SELECTOR, '.MatchCard__status-text___2PuYM').text
		except:
			continue
		home = broadcast.find_element(By.CSS_SELECTOR, '.MatchCard__team-name___3_9jo.MatchCard__team-one-name___2vN4J').text
		away = broadcast.find_element(By.CSS_SELECTOR, '.MatchCard__team-name___3_9jo.MatchCard__team-two-name___19p8a').text
		league = broadcast.find_element(By.CSS_SELECTOR, '.MatchCard__competition-label___3wq5P').text

		match = create_match(
			home=home,
			away=away,
			time=time,
			league=league
			)
		if match in matches:
			continue
		else:
			if (limit == 'lt' and int(time.split(':')[0]) < 6) or (limit == 'gt' and int(time.split(':')[0]) >= 6):
				if league not in leagues:
					leagues.append(league)

				matches.append(match)

	return matches, leagues


def show(matches, date):
	config = load_config(__file__)
	output = render_matches(matches, date, config, "name_fifa", channel_name="DAZN")
	pyperclip.copy(output)


if __name__ == '__main__':
	date = input("Podaj datę (YYYY-MM-DD):")
	matches = getMatches(date)
	show(matches, date)
	print("Rozpiska została skopiowana do schowka")
	input()