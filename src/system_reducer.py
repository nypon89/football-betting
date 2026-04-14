
from itertools import product

# ----------------------------------------
# PRIORITERA MARKERINGAR PER MATCH
# ----------------------------------------

def prioritize_signs(match):
    """
    Returnerar en lista med tillåtna tecken i prioritetsordning
    Ex: ["1"], ["1","X"], ["1","X","2"]
    """

    sign = match["sign"]
    values = match["values"]  # lista från classify_value()

    # Underspelad favorit -> spik
    if "VÄRDE 1 (underspelad)" in values:
        return ["1"]

    # Skrällvärde -> gardera bort favorit
    if "VÄRDE 2 (skräll)" in values:
        return ["X", "2"]

    # Överstreckad favorit -> gardera
    if "VARNING: överstreckad 1" in values:
        return ["X", "2"]

    # Kryssvärde
    if "VÄRDE X" in values:
        return ["X", "1"]

    # Annars: följ analysen
    if sign == "1":
        return ["1", "X"]
    if sign == "2":
        return ["2", "X"]

    return ["1", "X", "2"]


# ----------------------------------------
# BERÄKNA ANTAL RADER
# ----------------------------------------

def count_rows(selections):
    rows = 1
    for s in selections:
        rows *= len(s)
    return rows


# ----------------------------------------
# REDUCERA TILL MAX RADER
# ----------------------------------------

def reduce_to_max_rows(matches, max_rows=864):
    """
    matches = lista av dict:
    [
      {
        "match": "Arsenal-Everton",
        "signs": ["1","X","2"]
      },
      ...
    ]
    """

    selections = [m["signs"] for m in matches]

    while count_rows(selections) > max_rows:
        # Reducera bredaste match först
        widest = max(range(len(selections)), key=lambda i: len(selections[i]))

        # Prioriterad minskning: ta bort sistatecknet
        if len(selections[widest]) > 1:
            selections[widest] = selections[widest][:-1]
        else:
            break

    return selections


# ----------------------------------------
# GENERERA FÄRDIGA RADER (OM DU VILL SE DEM)
# ----------------------------------------

def generate_rows(selections):
    return list(product(*selections))
