from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from datetime import datetime, timedelta
import pyperclip

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_ROOT))

from common.config import load_config
from common.browser import create_driver
from common.models import create_match
from common.renderer import render_matches
from common.logging_utils import get_logger

logger = get_logger("TVP")

def getMatches(custom_date):

	driver = create_driver()

	url = "https://sport.tvp.pl/transmisje"

	try:
		driver.get(url)

		wait = WebDriverWait(driver, 10)

		cookies = wait.until(EC.element_to_be_clickable((By.ID, "onetrust-accept-btn-handler")))
		cookies.click()

		all_dates = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".epg-calendar__switch-toggle-button")))
		all_dates.click()

		days = driver.find_elements(By.CSS_SELECTOR, ".epg-day-set")
		months_translate = {'stycznia': '1', 'lutego': '2', 'marca': '3', 'kwietnia': '4', 'maja': '5', 'czerwca': '6',
			'lipca': '7', 'sierpnia': '8', 'września': '9', 'października': '10', 'listopada': '11', 'grudnia': '12'}

		matches = []
		leagues = []

		for day in days:
			date = day.find_element(By.CSS_SELECTOR, ".epg-day-set__date").text
			for x,y in months_translate.items():
				date = date.replace(x,y)

			today = datetime.fromisoformat(custom_date)
			tomorrow = today + timedelta(days=1)
			if datetime.strptime(date, "%d %m %Y") == today or datetime.strptime(date, "%d %m %Y") == tomorrow:
				broadcasts = day.find_elements(By.CSS_SELECTOR, '.epg-item')

				try:
					if datetime.strptime(date, "%d %m %Y") == today:
						matches, leagues = getDayInfo(broadcasts, matches, leagues, 'gt')
					elif datetime.strptime(date, "%d %m %Y") == tomorrow:
						matches, leagues = getDayInfo(broadcasts, matches, leagues, 'lt')
				except TimeoutException:
					logger.info("Brak meczów dnia %s", custom_date)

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
def getDayInfo(broadcasts, matches, leagues, limit):

	previous_time = None

	for broadcast in broadcasts:
		try:
			current_time = broadcast.find_element(By.CSS_SELECTOR, '.epg-item__hour').text

			if current_time:
				previous_time = current_time

		except NoSuchElementException:
			# take previous time
			pass

		if previous_time is None:
			logger.warning("Brak godziny dla pierwszego wpisu. Pomijam wpis.")
			continue

		time = previous_time

		title = broadcast.find_element(By.CSS_SELECTOR, '.epg-item__title').text
		if not any(d in title for d in [' – ', ' - ', ' –- ', ' -– ']): continue
		if '. ' not in title or any(w in title for w in ['atmosfera', 'kibice', 'analityczna', 'ławka']): continue
		teams, league = title.rsplit('. ', 1)

		if ' – ' in teams:
			home, away = teams.split(' – ')
		elif ' - ' in teams:
			home, away = teams.split(' - ')
		elif ' –- ' in teams:
			home, away = teams.split(' –- ')
		else:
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


def show(matches, date):
	config = load_config(__file__)
	output = render_matches(matches, date, config, "name_tvp", channel_name="sport.tvp.pl")
	pyperclip.copy(output)


if __name__ == '__main__':
	date = input("Podaj datę (YYYY-MM-DD):")
	matches = getMatches(date)
	show(matches, date)
	print("Rozpiska została skopiowana do schowka")
	input()