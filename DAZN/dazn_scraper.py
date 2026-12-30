from selenium.webdriver.common.by import By
from selenium.webdriver.common.actions.wheel_input import ScrollOrigin
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    ElementClickInterceptedException,
    ElementNotInteractableException,
    StaleElementReferenceException,
)
from selenium.webdriver.common.action_chains import ActionChains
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

def getMatches(custom_date):

	global driver
	driver = create_driver()

	url = "https://www.dazn.com/en-PL/schedule"
	try:
		driver.get(url)

		wait = WebDriverWait(driver, 90)

		try:
			cookies = wait.until(EC.element_to_be_clickable((By.ID, "onetrust-reject-all-handler")))
			cookies.click()
		except (
		        TimeoutException,
		        ElementClickInterceptedException,
		        ElementNotInteractableException,
		        StaleElementReferenceException,
		    ) as error:
		        print(f"[WARN] DAZN: Próba wciśnięcia banera Cookies nie powiodła się: {type(error).__name__}")


		# sleep(5)
		wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, '.schedule__schedule-container___24S6E')))
		nextSportBtn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, '.sports-filter__btn-style-right___2ll75')))
		for attempt in range(1, 6):
			try:
				nextSportBtn.click()
				sleep(1)
				football_filter = wait.until(EC.element_to_be_clickable((By.XPATH, './/li[@data-test-id="SPORTFILTER_LIST_ITEM"]/span[text()="Football"]')))
				football_filter.click()
				break
			except (
		        TimeoutException,
		        ElementClickInterceptedException,
		        ElementNotInteractableException,
		        StaleElementReferenceException,
		    ) as error:
		        print(
		            f"[WARN] DAZN: Próba {attempt}/5 "
		            f"wybrania filtra Football nie powiodła się: "
		            f"{type(error).__name__}"
		        )

		else:
			raise RuntimeError("DAZN: Nie udało się wybrać filtra Football po 5 próbach.")

		[driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.END) for x in range(10)]

		matches = []
		leagues = []

		try:
			day = wait.until(EC.visibility_of_element_located((By.XPATH, './/section[@date="' + custom_date + '"]')))
			matches, leagues = getDayInfo(day, matches, leagues, 'gt')
		except TimeoutException:
			print("[INFO] Brak meczów dnia", custom_date)

		try:
			tomorrow = datetime.fromisoformat(custom_date) + timedelta(days=1)
			next_day = driver.find_element(By.XPATH, './/section[@date="' + str(tomorrow.date()) + '"]')
			matches, leagues = getDayInfo(next_day, matches, leagues, 'lt')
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
						'link': match["link"]
						})
			games.append(league)

		return games

	finally:
		driver.quit()


# limit: gt -> >= 6:00, lt -> < 6:00
def getDayInfo(day, matches, leagues, limit):
	nextBtn = day.find_element(By.CSS_SELECTOR, ".custom-swiper-button-next")

	if nextBtn.is_enabled():
		scroll_origin = ScrollOrigin.from_element(nextBtn)
		ActionChains(driver).scroll_from_origin(scroll_origin, 0, 150).perform()

	while True:
		broadcasts = day.find_elements(By.XPATH, './/div[@aria-hidden="false"]')

		for broadcast in broadcasts:
			time = broadcast.find_element(By.CSS_SELECTOR, '.tile-labels__label___3lzBB.tile-labels__date-and-time___3AK7b').text
			title = broadcast.find_element(By.CSS_SELECTOR, '.tile__title___3VcYJ').text
			try:
				home, away = title.split(' vs. ')
			except ValueError:
				home = title
				away = ''
			league = broadcast.find_element(By.CSS_SELECTOR, '.tile__subtitle-container___2DukV').text
			link = broadcast.find_element(By.CSS_SELECTOR, '.tile__link___vuQG1').get_attribute("href")

			match = create_match(
				home=home,
				away=away,
				time=time,
				league=league,
				link=link
				)
			if match in matches:
				continue
			else:
				if (limit == 'lt' and int(time.split(':')[0]) < 6) or (limit == 'gt' and int(time.split(':')[0]) >= 6):
					if league not in leagues:
						leagues.append(league)

					matches.append(match)

		if nextBtn.is_enabled():
			nextBtn.click()
			# content needs to load a bit
			sleep(1)
		else:
			return matches, leagues


def show(matches, date):
	config = load_config(__file__)
	output = render_matches(matches, date, config, "name_dazn", channel_name="DAZN")
	pyperclip.copy(output)




if __name__ == '__main__':
	date = input("Podaj datę (YYYY-MM-DD):")
	matches = getMatches(date)
	show(matches, date)
	print("Rozpiska została skopiowana do schowka")
	input()
