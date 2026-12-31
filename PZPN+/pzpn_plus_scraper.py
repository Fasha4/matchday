from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import NoSuchElementException, ElementClickInterceptedException, ElementNotInteractableException, TimeoutException, StaleElementReferenceException
from datetime import datetime, timedelta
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
from common.logging_utils import get_logger

logger = get_logger("PZPN+")

def getMatches(custom_date):

	driver = create_driver()

	url = "https://pzpnplus.pl/playlist/254/DEFAULT/Ju%C5%BC%20wkr%C3%B3tce?componentId=760"

	try:
		driver.get(url)

		wait = WebDriverWait(driver, 2)

		today = datetime.fromisoformat(custom_date)

		shadow_root = wait.until(EC.presence_of_element_located((By.ID, "usercentrics-cmp-ui")))

		cookies = driver.execute_script('return arguments[0].shadowRoot', shadow_root).find_element(By.CSS_SELECTOR, ".uc-deny-button")
		cookies.click()


		try:
			moreBtn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".MediaButton.MediaButton--transparent.MediaButton--middle")))
			moreBtn.click()
			sleep(1)
		except TimeoutException:
			logger.info("Przycisk 'Więcej' nie jest dostępny.")
		except (
			ElementClickInterceptedException,
			ElementNotInteractableException,
			StaleElementReferenceException,
		) as error:
			logger.warning("Nie udało się kliknąć przycisku 'Więcej': %s", type(error).__name__)

		eventCards = driver.find_elements(By.CSS_SELECTOR, ".ListComponentItemFrame")

		matches = []
		leagues = []


		for i in range(len(eventCards)):

			detail_opened = False

			try:
				if i != 0:
					try:
						moreBtn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, ".MediaButton.MediaButton--transparent.MediaButton--middle")))
						moreBtn.click()
						sleep(1)
					except TimeoutException:
						logger.info("Przycisk 'Więcej' nie jest dostępny.")
					except (
						ElementClickInterceptedException,
						ElementNotInteractableException,
						StaleElementReferenceException,
					) as error:
						logger.warning("Nie udało się kliknąć przycisku 'Więcej': %s", type(error).__name__)

					wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".ListComponentItemFrame")))
					eventCards = driver.find_elements(By.CSS_SELECTOR, ".ListComponentItemFrame")

				driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ESCAPE)
				driver.execute_script("arguments[0].scrollIntoView(true);", eventCards[i])
				sleep(0.3)

				eventCards[i].click()
				detail_opened = True

				wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, ".start-date")))
				date = datetime.strptime(driver.find_element(By.CSS_SELECTOR, ".start-date").text, "%d.%m.%Y")

				if date < today:
					continue
				elif date > today:
					break

				details = driver.find_element(By.XPATH, './/button[text()="Szczegóły"]')
				details.click()
				try:
					comm = driver.find_element(By.CSS_SELECTOR, ".MediaPeople__director").text.split(': ')[-1]
				except NoSuchElementException:
					comm = ''

				teams = driver.find_elements(By.CSS_SELECTOR, ".MatchTeamHeader__name")
				home, away = teams[0].text, teams[1].text
				league = driver.find_element(By.CSS_SELECTOR, ".match-league-info__name").text
				time = (datetime.strptime(driver.find_element(By.CSS_SELECTOR, ".start-time").text, "%H:%M") + timedelta(minutes=10)).strftime("%H:%M")
				link = driver.current_url

				if league not in leagues:
					leagues.append(league)

				match = create_match(
					home=home,
					away=away,
					time=time,
					league=league,
					comm=comm,
					link=link
					)

				matches.append(match)

			except Exception as error:
				logger.error("Błąd podczas przetwarzania meczu {i + 1}: %s: %s", type(error).__name__, error)
				continue

			finally:
				if detail_opened:
					driver.back()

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
						'comm': match["comm"],
						'link': match["link"]
						})
			games.append(league)

		return games

	finally:
		driver.quit()


def show(matches, date):
	config = load_config(__file__)
	output = render_matches(matches, date, config, "name_pzpn", channel_name="PZPN+")
	pyperclip.copy(output)


if __name__ == '__main__':
	date = input("Podaj datę (YYYY-MM-DD):")
	matches = getMatches(date)
	show(matches, date)
	print("Rozpiska została skopiowana do schowka")
	input()