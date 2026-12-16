"""Le cœur du marché à files d'ordres (docs/designs/niveau-2-j1-commerce.md, Technical Plan,
point 3, amendement 1 ; plan détaillé, « Interfaces (amendement 1) »).

Une fonction par mécanique (objectif 20) :
- `ladder` (`ladder.py`) : l'échelle d'une station ;
- `match` (`matching.py`) : le rapprochement d'un ordre de marché, sans rien modifier ;
- `fee` (`fees.py`) : les frais de mise en file ;
- `expired` (`expiry.py`) : les ordres qui expirent à un tick ;
- `transfer` (`hangar.py`) : le transfert entre le hangar et la soute ;
- `dock`, `undock` (`docking.py`) : l'amarrage.

`step` applique ce qu'elles rendent : il écrit les paiements, le séquestre, la taxe et les
événements.
"""
