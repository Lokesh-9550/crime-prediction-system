"""Generate a synthetic, labelled incident dataset.

There is no freely redistributable real crime-report corpus that ships with a
project like this, so we generate a realistic **synthetic** dataset locally.
Each row contains a free-text incident ``description`` (the NLP input), a set of
structured fields (``location``, ``occurred_at``) and the ground-truth
``category`` label.

The descriptions are built from category-specific templates and vocabulary so
that each category has a distinctive "signal" a text classifier can learn,
while shared filler clauses add realistic noise. Generation is seeded, so the
dataset -- and therefore the trained model -- is fully reproducible.

Run directly to (re)generate the CSV::

    python -m ml.generate_data --per-category 220
"""
import argparse
import os
import random
from datetime import datetime, timedelta

import pandas as pd

from ml import default_dataset_path

# The incident categories the model learns to distinguish.
CATEGORIES = [
    "Theft",
    "Burglary",
    "Assault",
    "Vandalism",
    "Fraud",
    "Drug Offense",
    "Traffic Incident",
    "Robbery",
]

# Shared vocabulary used to fill template placeholders. Every template is
# formatted with all keys, and str.format simply ignores the ones it does not
# reference, so templates can pull whichever fillers they need.
FILLERS = {
    "item": [
        "wallet", "purse", "mobile phone", "laptop", "bicycle", "backpack",
        "handbag", "set of tools", "pair of headphones", "credit card",
    ],
    "place": [
        "a coffee shop", "the train station", "a parking lot", "a shopping mall",
        "the public library", "a bus stop", "a downtown sidewalk", "a park bench",
        "a gas station", "an office lobby",
    ],
    "residence": [
        "single-family home", "ground-floor apartment", "townhouse",
        "condominium unit", "suburban house", "duplex",
    ],
    "store": [
        "convenience store", "electronics shop", "pharmacy", "clothing retailer",
        "supermarket", "jewelry store", "liquor store",
    ],
}

# Street / area names used for the structured ``location`` field.
LOCATIONS = [
    "N Main St", "5th Avenue", "Riverside Dr", "Oak Street", "Elm Street",
    "Market Square", "Lincoln Blvd", "Harbor Way", "Sunset Blvd", "Maple Ave",
    "Church Street", "Union Square", "Pine Hill Rd", "Bridge Street",
    "Washington Ave", "Franklin St",
]

# Category-neutral trailing clauses that add realistic noise without leaking the
# label (they could plausibly follow any incident type).
EXTRA_CLAUSES = [
    "No suspects have been identified at this time.",
    "The incident was captured on nearby surveillance cameras.",
    "A report was filed and assigned for follow-up.",
    "Witnesses at the scene provided statements to responding officers.",
    "The complainant requested a copy of the report for insurance purposes.",
    "Responding units documented the scene and collected evidence.",
]

# Category-specific sentence templates. The distinctive verbs / nouns in each
# set are what the TF-IDF model keys on.
TEMPLATES = {
    "Theft": [
        "Victim reported that their {item} was stolen from {place} while left unattended.",
        "A suspect was seen shoplifting a {item} from a {store} before fleeing on foot.",
        "The complainant's {item} was taken without permission after being left in plain view.",
        "Store staff reported an individual concealing merchandise and leaving without paying.",
        "A {item} was stolen from an unlocked locker sometime during the afternoon.",
        "The victim discovered their {item} missing and believes it was taken by a passer-by.",
    ],
    "Burglary": [
        "An unknown suspect forced entry through a rear window of a {residence} and removed electronics.",
        "The homeowner returned to find the {residence} ransacked and several valuables missing.",
        "A break-in was reported at a {residence}; the front-door lock had been pried open.",
        "Entry was gained to an unoccupied {residence} and jewelry was taken from a bedroom.",
        "Neighbours reported a suspect climbing through a window of a vacant {residence}.",
        "The victim's {residence} was burglarized while they were away, with drawers left overturned.",
    ],
    "Assault": [
        "Two individuals were involved in a physical altercation outside {place}, leaving one injured.",
        "The victim reported being punched repeatedly by an unknown assailant near {place}.",
        "A fight broke out at {place} and a person was struck several times before bystanders intervened.",
        "The complainant sustained visible injuries after being attacked during an argument.",
        "A suspect shoved and kicked the victim following a verbal dispute at {place}.",
        "Officers responded to a report of a man threatening and physically striking another person.",
    ],
    "Vandalism": [
        "Graffiti was spray-painted across the exterior wall of {place} overnight.",
        "A parked vehicle was keyed and had its side mirror smashed near {place}.",
        "Public property at {place} was defaced with paint and several windows were broken.",
        "The complainant reported that their fence was deliberately damaged and knocked over.",
        "Unknown suspects slashed the tires of a vehicle and scratched the paintwork.",
        "A storefront window was shattered with a rock and the wall was tagged with graffiti.",
    ],
    "Fraud": [
        "The victim reported unauthorized transactions on their credit card totalling several hundred dollars.",
        "A resident fell victim to a phishing scam and disclosed their banking credentials to an impersonator.",
        "Fraudulent charges appeared after the victim's identity was used to open a new account.",
        "The complainant was deceived by a fake online seller and never received the paid-for goods.",
        "A caller impersonating a bank official tricked the victim into transferring money.",
        "Someone used the victim's stolen card details to make several unauthorized online purchases.",
    ],
    "Drug Offense": [
        "A suspect was found in possession of a controlled substance during a stop near {place}.",
        "Officers discovered narcotics and drug paraphernalia inside a vehicle parked at {place}.",
        "A report was filed regarding suspected drug distribution occurring around {place}.",
        "An individual was observed selling small packages believed to contain illegal narcotics.",
        "Paraphernalia and a quantity of a controlled substance were recovered during a search.",
        "The suspect was detained after being seen using illegal drugs in a public restroom.",
    ],
    "Traffic Incident": [
        "Two vehicles collided at the intersection of {place}, resulting in minor injuries.",
        "A hit-and-run was reported after a parked car was struck near {place}.",
        "A driver was rear-ended while stopped at a red light close to {place}.",
        "A speeding vehicle lost control and crashed into a road-side barrier.",
        "A motorcyclist and a car were involved in a collision that blocked one lane.",
        "The complainant's vehicle was sideswiped by a driver who failed to yield.",
    ],
    "Robbery": [
        "A store clerk was robbed at gunpoint and the suspect demanded cash from the register.",
        "The victim was mugged near {place} when a suspect threatened them and took their belongings.",
        "An armed suspect held up a {store} and fled with cash before police arrived.",
        "The complainant was approached, threatened with a weapon, and forced to hand over their {item}.",
        "Two suspects cornered the victim and violently took their {item} and cash.",
        "A masked individual entered a {store}, brandished a knife and demanded money.",
    ],
}


def _make_description(rng, category):
    """Build a single description string for the given category."""
    template = rng.choice(TEMPLATES[category])
    description = template.format(
        item=rng.choice(FILLERS["item"]),
        place=rng.choice(FILLERS["place"]),
        residence=rng.choice(FILLERS["residence"]),
        store=rng.choice(FILLERS["store"]),
    )
    # ~40% of rows get a category-neutral trailing clause to add realistic noise.
    if rng.random() < 0.4:
        description = description + " " + rng.choice(EXTRA_CLAUSES)
    return description


def generate_dataset(out_path=None, per_category=220, seed=42):
    """Generate the dataset and write it to ``out_path`` as CSV.

    Returns the resulting :class:`pandas.DataFrame`.
    """
    if out_path is None:
        out_path = default_dataset_path()

    rng = random.Random(seed)
    now = datetime.now()
    rows = []

    for category in CATEGORIES:
        for _ in range(per_category):
            occurred_at = now - timedelta(
                days=rng.randint(0, 179),
                hours=rng.randint(0, 23),
                minutes=rng.randint(0, 59),
            )
            rows.append(
                {
                    "description": _make_description(rng, category),
                    "category": category,
                    "location": rng.choice(LOCATIONS),
                    "occurred_at": occurred_at.replace(microsecond=0).isoformat(),
                }
            )

    rng.shuffle(rows)
    frame = pd.DataFrame(rows, columns=["description", "category", "location", "occurred_at"])

    directory = os.path.dirname(os.path.abspath(out_path))
    if directory:
        os.makedirs(directory, exist_ok=True)
    frame.to_csv(out_path, index=False)
    return frame


def main():
    parser = argparse.ArgumentParser(description="Generate a synthetic incident dataset.")
    parser.add_argument(
        "--out", default=None, help="Output CSV path (defaults to MODEL_DIR/dataset.csv)."
    )
    parser.add_argument(
        "--per-category", type=int, default=220, help="Rows to generate per category."
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed.")
    args = parser.parse_args()

    out_path = args.out or default_dataset_path()
    frame = generate_dataset(out_path, per_category=args.per_category, seed=args.seed)
    print(
        "Generated %d incidents across %d categories -> %s"
        % (len(frame), len(CATEGORIES), out_path)
    )


if __name__ == "__main__":
    main()
