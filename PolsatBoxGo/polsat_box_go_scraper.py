from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException
import datetime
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

	url = "https://polsatboxgo.pl/live"

	try:
		driver.get(url)

		wait = WebDriverWait(driver, 10)

		cookies = wait.until(EC.element_to_be_clickable((By.ID, "onetrust-reject-all-handler")))
		cookies.click()

		days = driver.find_elements(By.CSS_SELECTOR, ".sc-deb9d733-0.dbDJjE")

		for day in days:
			events = day.find_elements(By.CSS_SELECTOR, ".sc-85544658-2.gBxusE") + day.find_elements(By.CSS_SELECTOR, ".sc-85544658-2.fJzRxv")

			try:
				# Date after dot
				date_element = day.find_element(By.CSS_SELECTOR, ".sc-ec8ec95b-2.fkBxWy")
			except NoSuchElementException:
				# "Dzisiaj" or "Jutro"
				date_element = day.find_element(By.CSS_SELECTOR, ".sc-ec8ec95b-1.VbqXH")

				if date_element.text == "Dzisiaj":
					date = datetime.date.today()
				elif date_element.text == "Jutro":
					date = datetime.date.today() + datetime.timedelta(days=1)
				else:
					raise ValueError(f"Nieznany format: {date_element.text}")
			else:
				date = datetime.datetime.strptime(date_element.text + '2027', '%d.%m%Y').date()


			if date < datetime.date.fromisoformat(custom_date):
				continue
			elif date > datetime.date.fromisoformat(custom_date):
				break

			matches = []
			leagues = []

			for match in events:
				time, league = match.find_element(By.XPATH, './/div[@class="sc-df9fa2a3-0 dDsCJD"]/span[@class="sc-df9fa2a3-1 eBDyun"]').text.split(' • ')
				time = (datetime.datetime.strptime(time, '%H:%M') + datetime.timedelta(minutes=10)).strftime('%H:%M')
				try:
					try:
						home, away = match.find_element(By.XPATH, './/div[@class="sc-df9fa2a3-0 bTtVHP"]/span[@class="sc-df9fa2a3-1 eBDyun"]').text.split(' - ')
					except Exception:
						home, away = match.find_element(By.XPATH, './/div[@class="sc-df9fa2a3-0 bTtVHP"]/span[@class="sc-df9fa2a3-1 eBDyun"]').text.split(' – ')
				except Exception:
					continue

				if league not in leagues:
					leagues.append(league)

				match = create_match(
					home=home,
					away=away,
					time=time,
					league=league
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
						'time': match["time"]
						})
			games.append(league)

		return games

	finally:
		driver.quit()

def show(matches, date):
	config = load_config(__file__)
	output = render_matches(matches, date, config, "name_polsat", channel_name="PolsatBoxGo")
	pyperclip.copy(output)

if __name__ == '__main__':
	date = input("Podaj datę (YYYY-MM-DD):")
	matches = getMatches(date)
	show(matches, date)
	print("Rozpiska została skopiowana do schowka")
	input()