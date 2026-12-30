from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService

def create_driver(
	headless=True,
	window_size=(1920, 1080)
	):

	options = webdriver.ChromeOptions()
	# options.add_argument('--headless=new')

	width, height = window_size
	options.add_argument(f'--window-size={width},{height}')

	options.add_experimental_option('excludeSwitches', ['enable-logging'])
	options.add_argument('log-level=3')
	options.add_argument('--disable-search-engine-choice-screen')

	return webdriver.Chrome(service=ChromeService(), options=options)