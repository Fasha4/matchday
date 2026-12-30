from datetime import datetime, timedelta, time


def is_next_day(match_time, date):
	current = datetime.strptime(match_time, '%H:%M')
	todayDays = ["poniedziałku", "wtorku", "środy", "czwartku", "piątku", "soboty", "niedzieli"]
	tomorrowDays = ["poniedziałek", "wtorek", "środę", "czwartek", "piątek", "sobotę", "niedzielę"]
	dayInfo = ''
	if time(hour=0) <= current.time() < time(hour=6):
		date = datetime.fromisoformat(date)

		today = date.weekday()
		tomorrow = (date + timedelta(days=1)).weekday()

		dayInfo = todayDays[today] + " na " + tomorrowDays[tomorrow]
		return True, dayInfo
	else:
		return False, dayInfo
