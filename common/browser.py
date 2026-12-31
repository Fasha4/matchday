from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService

def create_driver(
	headless=True,
	window_size=(1920, 1080),
	user_agent=False
	):

	options = webdriver.ChromeOptions()

	if headless:
		options.add_argument('--headless=new')

	width, height = window_size
	options.add_argument(f'--window-size={width},{height}')

	options.add_experimental_option('excludeSwitches', ['enable-logging'])
	options.add_argument('log-level=3')
	if user_agent:
		options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.0.0 Safari/537.36')

	options.add_argument('--disable-search-engine-choice-screen')

	return webdriver.Chrome(service=ChromeService(), options=options)