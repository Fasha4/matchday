def create_match(home, away, time, league, *, link=None, comm=None, channel=None):

    match = {
        "home": home,
        "away": away,
        "time": time,
        "league": league
    }

    if link is not None:
        match["link"] = link

    if comm is not None:
        match["comm"] = comm

    if channel is not None:
        match["channel"] = channel

    return match