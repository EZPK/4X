# Décisions d'architecture (ADR)

**Rôle de ce dossier.** `docs/designs/architecture-niveau-1.md` fait foi. Une ADR enregistre une décision prise après le 2026-10-31 qui change une interface, un invariant ou un choix décrit dans ce document. Une ADR acceptée modifie, dans la même pull request, la section du niveau 1 qu'elle concerne. L'ADR garde la raison du changement, et le niveau 1 garde la règle. Une ADR enregistre aussi une décision qui revient sur une option écartée par une ADR acceptée, même si elle ne modifie aucune section du niveau 1. Les décisions du 2026-10-31 restent dans le niveau 1, sans ADR.

## Modèle

Fichier `docs/adr/NNNN-titre-court.md` :

- **Numéro :**
- **Titre :**
- **Statut :** proposée | acceptée | remplacée par n° …
- **Date :**
- **Décideur :** le propriétaire
- **Contexte :**
- **Options :**
- **Décision :**
- **Conséquences :**
- **Condition de révision :**
- **Section du niveau 1 modifiée :**

## Index

0001 — Écarts du niveau 2 de M0 décidés le 2026-11-01 — acceptée
0002 — Règles `deny` et worktrees liés — acceptée
0003 — `observe` reçoit les réglages — acceptée
0004 — Fourchettes de la tranche 0 — remplacée par n° 0019
0005 — Visibilité par proximité — acceptée
0006 — Un client en mode texte au style rétro 8 bits, plutôt qu'un client ASCII — acceptée
0007 — Les liens de la carte en caractères Braille — acceptée
0008 — `tools` importe `clients` et `policies` — acceptée
0009 — Les événements passent au Parquet sans changer de version — acceptée
0010 — Quatre voies en parallèle plutôt qu'une suite unique de jalons — acceptée
0011 — La conservation des biens compte les stocks des stations — acceptée
0012 — Des courbes en caractères Braille et des icônes d'unités — acceptée
0013 — Le calcul du prix vit dans `schema` — acceptée
0014 — Chaque mécanique arrive avec un PNJ qui la joue — acceptée
0015 — La conservation des ordres et les calculs du marché — acceptée
0016 — Les jalons de jeu J2 à J4 — acceptée
0017 — Chaque fonctionnalité s'essaie dans le vrai jeu, préparé, avant sa conception et avant sa fusion — acceptée
0018 — Un circuit allégé pour les changements d'interface, et une charte de l'interface — acceptée
0019 — La taille du monde, les ressources et les modules — acceptée
