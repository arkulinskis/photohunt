"""The words the children see on their screen, in one place: Pages/Play shows them, and the live board shows the grown-up the
same words under "What the children see now".

    kidview.words(phase, hunt, total, bingo=0, quiet=False)  -> (headline, line under it)
"""


def words(phase, h, total, bingo=0):
    quiet = bool(h.get("quiet") or h.get("calm") or h.get("school"))
    task = h["kind"] == "task"
    together = h.get("win_style") == "together"
    if phase == "lobby":
        return h["title"], "Waiting for the grown-up to press Start..."
    if phase == "pause":
        return "Little break!", "The hunt is resting and so is the clock. Your candles stay lit."
    if phase == "ready":
        if h.get("time_limit") and not quiet:
            return h["title"], "Find all %d %s! When you press Go, your clock starts." % (total, "tasks" if task else "treasures")
        return h["title"], "Find all %d! Press Go when you're ready." % total
    if phase == "hunt":
        if quiet:
            return ("One thing at a time" if h.get("calm") else "Stay with your group"), "Take your time. Every %s lights a candle." % ("task" if task else "find")
        if h["kind"] == "bingo":
            return ("Photo bingo!" if not bingo else ("BINGO!" if bingo == 1 else "%d BINGOs!" % bingo),
                    "Find a whole row for a BINGO. Find them all to light every candle!")
        return ("Do them all!" if task else "Find them all!"), ("Every find lights a candle on the cake." + (" Team cake: everyone's finds count!" if together else ""))
    return "The candles are lit", "Everybody blows out their cake on the screen and gets an award."
