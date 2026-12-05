# La formation « Compétences numériques » augmente-t-elle les revenus ?

Ozkan Hasan · DM2

## Explication du projet

On étudie 2 500 personnes inscrites au chômage fin 2023. Certaines ont suivi en 2024 la formation
« Compétences numériques ». La question : **cette formation augmente-t-elle les revenus ?**

Comparer simplement les formés aux autres donne 248 €/mois d'écart, mais les deux groupes n'étaient pas
identiques au départ. Après correction par plusieurs méthodes, l'estimation retenue (double différence) est de
**187 €/mois** pour les personnes formées.

**Document complet (PDF) : [Évaluation de la formation Compétences numériques](Evaluation_formation_competences_numeriques.pdf)**

La suite de cette page reprend le contenu de ce document, avec les figures produites par les fichiers de calculs.

## Fichiers de calculs par partie

| Partie | Ce qui est calculé | Fichier |
|---|---|---|
| [A](#a-analyse-descriptive) | Qualité des données, évolution des revenus, diplôme et zone | [A_analyse_descriptive.py](calculs/A_analyse_descriptive.py) |
| [B](#b-statistique-décisionnelle) | Test t sur le revenu, test du khi-deux sur l'emploi | [B_statistique_decisionnelle.py](calculs/B_statistique_decisionnelle.py) |
| [C](#c-régression-simple) | Régression linéaire et régression logistique simples | [C_regression_simple.py](calculs/C_regression_simple.py) |
| [D1 et D2](#d1-et-d2-cadre-causal-et-graphe-causal) | Graphe causal | [D1_D2_graphe_causal.py](calculs/D1_D2_graphe_causal.py) |
| [D3](#d3-comparaison-naïve-et-équilibre) | Comparaison naïve et équilibre des groupes | [D3_comparaison_naive.py](calculs/D3_comparaison_naive.py) |
| [D4](#d4-ajustement-par-régression) | Effet ajusté par régression | [D4_regressions.py](calculs/D4_regressions.py) |
| [D5](#d5-score-de-propension) | Score de propension | [D5_score_propension.py](calculs/D5_score_propension.py) |
| [D6](#d6-la-famille-des-effets-moyens) | ATE, ATT, ATU, ATO, ATM (trois méthodes) | [D6_effets_moyens.py](calculs/D6_effets_moyens.py) |
| [D7](#d7-double-différence-et-test-placebo) | Double différence et test placebo | [D7_double_difference.py](calculs/D7_double_difference.py) |
| [D8](#d8-hétérogénéité-cate-gate-et-rentabilité) | Effet selon le profil et le diplôme, rentabilité | [D8_heterogeneite.py](calculs/D8_heterogeneite.py) |
| [D9](#d9-synthèse-et-recommandation) | Tableau final de toutes les estimations | [D9_synthese.py](calculs/D9_synthese.py) |

Autres fichiers : [commun.py](calculs/commun.py) (code partagé), [lancer_tout.py](calculs/lancer_tout.py)
(lance toutes les parties), [le fichier de données](data/projet3_economie_formation.csv) et le dossier
`figures/` (graphiques produits).

## Lancer les calculs

Les bibliothèques nécessaires sont listées et expliquées dans [requirements.txt](requirements.txt).
Dans PowerShell, depuis ce dossier :

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

```powershell
.\.venv\Scripts\python.exe calculs\lancer_tout.py
```

Pour une seule partie, par exemple la partie B :

```powershell
.\.venv\Scripts\python.exe calculs\B_statistique_decisionnelle.py
```

---

## A. Analyse descriptive

Calcul : [A_analyse_descriptive.py](calculs/A_analyse_descriptive.py)

### A1. Qualité des données et population

- **Résultat :** 2 500 personnes, aucune valeur manquante ni doublon. En moyenne : 39,8 ans, 15,7 ans d'expérience, 10,0 mois de chômage. 60 % ont au plus le Bac, 64 % vivent en ville.
- **En clair :** La base est complète et cohérente.
- **Population concernée :** Tous les inscrits au chômage fin 2023.
- **Limite :** Des données propres ne garantissent pas que les volontaires ressemblent aux autres.

| Variable (N = 2 500) | Moyenne | Médiane | Écart-type | Min | Max |
|---|---|---|---|---|---|
| Âge (ans) | 39,8 | 39,5 | 11,7 | 20 | 60 |
| Expérience (ans) | 15,7 | 15,0 | 11,7 | 0 | 41 |
| Durée de chômage (mois) | 10,0 | 8,0 | 7,0 | 1 | 48 |

| Diplôme | Effectif | Part | | Zone | Effectif | Part |
|---|---|---|---|---|---|---|
| CAP-BEP | 749 | 30,0 % | | Rurale | 893 | 35,7 % |
| Bac | 752 | 30,1 % | | Urbaine | 1 607 | 64,3 % |
| Bac+2 | 547 | 21,9 % | | | | |
| Bac+3 et plus | 452 | 18,1 % | | | | |

### A2. Évolution des revenus

- **Résultat :** Revenu moyen : 1 504 € en 2022, 1 528 € en 2023, 1 640 € en 2025.
- **En clair :** Les revenus montent peu avant la formation, puis davantage.
- **Population concernée :** Tous, formés et non-formés.
- **Limite :** La moyenne mélange deux groupes différents.

| Année | Moyenne | Médiane | Écart-type | Q1 | Q3 |
|---|---|---|---|---|---|
| 2022 | 1 504 € | 1 500 € | 341 € | 1 272 € | 1 733 € |
| 2023 | 1 528 € | 1 522 € | 339 € | 1 310 € | 1 749 € |
| 2025 | 1 640 € | 1 640 € | 360 € | 1 392 € | 1 891 € |

![Figure 1](figures/figure_01.png)
![Figure 2](figures/figure_02.png)

**Figures 1 et 2. Lecture :** les formés gagnent davantage et les courbes sont presque parallèles avant 2024, puis celle des formés monte nettement plus vite en 2025.

### A3. Diplôme, zone et participation

- **Résultat :** Revenu 2023 : de 1 334 € (CAP-BEP) à 1 770 € (Bac+3 et plus) ; 1 556 € en ville, 1 480 € à la campagne. Participation : 36,5 % (912 personnes), soit 39 % en ville et 32 % à la campagne.
- **En clair :** Les diplômés gagnent plus ; les citadins se sont davantage inscrits.
- **Population concernée :** Tous, par diplôme et par zone.
- **Limite :** Ces écarts décrivent, ils n'expliquent pas.

![Figure 3](figures/figure_03.png)
![Figure 4](figures/figure_04.png)

**Figures 3 et 4. Lecture :** le revenu 2023 monte avec le diplôme et il est un peu plus élevé en ville.

---

## B. Statistique décisionnelle

Calcul : [B_statistique_decisionnelle.py](calculs/B_statistique_decisionnelle.py)

### B4 (a). Test t sur le revenu 2025

- **Résultat :** Écart de 248 €/mois, IC 95 % [221 ; 275], t = 17,8, p < 0,001 : significatif à 5 %.
- **En clair :** Les formés gagnent plus que les autres, et ce n'est pas un hasard.
- **Population concernée :** Formés comparés aux non-formés.
- **Limite :** Le test ne prouve pas que la formation cause l'écart.

### B4 (b). Test du khi-deux sur l'emploi 2025

- **Résultat :** 66,6 % en emploi contre 48,4 %, χ² = 77,0, p < 0,001 : significatif à 5 %.
- **En clair :** Les formés sont plus souvent en emploi.
- **Population concernée :** Formés comparés aux non-formés.
- **Limite :** Les différences entre les deux groupes ne sont pas prises en compte.

---

## C. Régression simple

Calcul : [C_regression_simple.py](calculs/C_regression_simple.py)

### C5. Revenu 2023 et expérience

- **Résultat :** revenu_2023 = 1 393 + 8,58 × expérience ; R² = 0,088.
- **En clair :** Une année d'expérience va avec environ 8,6 € de plus par mois, mais explique peu les écarts (9 %).
- **Population concernée :** Tous.
- **Limite :** Simple lien : le diplôme et la zone sont ignorés.

![Figure 5](figures/figure_05.png)

**Figure 5. Lecture :** la droite monte légèrement, mais les points restent très dispersés.

### C6. Emploi 2025 et durée de chômage

- **Résultat :** Odds ratio de 0,77 pour 6 mois de chômage en plus, IC 95 % [0,72 ; 0,83].
- **En clair :** Avec 6 mois de chômage en plus, le rapport des chances d'être en emploi baisse d'environ 23 %.
- **Population concernée :** Tous.
- **Limite :** Un seul facteur étudié.

---

## D. Inférence causale

### D1 et D2. Cadre causal et graphe causal

Calcul : [D1_D2_graphe_causal.py](calculs/D1_D2_graphe_causal.py)

**Définitions (D1)**

- **Unité :** une personne inscrite au chômage fin 2023.
- **Traitement :** la formation suivie en 2024.
- **Résultat :** le revenu mensuel 2025 (et l'emploi 2025).
- **Résultats potentiels :** le revenu avec formation Y(1) et sans Y(0). Un seul est observé.
- L'**ATT** (effet sur les formés) juge le programme volontaire ; l'**ATU** (effet sur les non-formés) compte pour ouvrir de nouvelles places.

**Classement des variables (D2)**

| Catégorie | Variables |
|---|---|
| Confusion observée | âge, diplôme, expérience, durée de chômage, zone |
| Confusion non observée | motivation |
| Résultats passés | revenus 2022 et 2023 |
| Résultats | revenu et emploi 2025 |

![Figure A](figures/figure_A.png)

**Figure A. Lecture :** chaque flèche est une cause supposée ; les flèches bleues épaisses sont l'effet causal étudié et les flèches en pointillés partent de la motivation, qu'on ne mesure pas.

### D3. Comparaison naïve et équilibre

Calcul : [D3_comparaison_naive.py](calculs/D3_comparaison_naive.py)

- **Résultat :** Écart brut : 248 €/mois (1 797 contre 1 549 €). Avant formation, formés contre non-formés : CAP-BEP 42 % contre 23 % ; ville 68 % contre 62 %. Différences standardisées : chômage 0,35, revenu 2022 0,18, revenu 2023 0,18.
- **En clair :** Les deux groupes ne se ressemblaient pas avant la formation.
- **Population concernée :** Tous.
- **Limite :** L'écart brut mélange la formation et ces différences.

| Avant formation | Formés | Non-formés | Différence standardisée |
|---|---|---|---|
| Âge (ans) | 39,70 | 39,83 | -0,01 |
| Expérience (ans) | 16,24 | 15,43 | 0,07 |
| Durée de chômage (mois) | 11,63 | 9,14 | 0,35 |
| Revenu 2022 (€) | 1 543 | 1 482 | 0,18 |
| Revenu 2023 (€) | 1 567 | 1 506 | 0,18 |

### D4. Ajustement par régression

Calcul : [D4_regressions.py](calculs/D4_regressions.py)

**(a) Régression linéaire sur le revenu 2025**

- **Résultat :** Effet de la formation : 357 € sans le revenu 2023, 200 € avec.
- **En clair :** L'écart fond quand on compare des personnes qui gagnaient autant avant.
- **Population concernée :** Tous, à profil égal.
- **Limite :** Le revenu passé reflète la motivation, mais seulement en partie.

**(b) Régression logistique sur l'emploi 2025**

- **Résultat :** Sans revenu 2023 : odds ratio 3,58, effet marginal moyen +26,4 points. Avec revenu 2023 : odds ratio 2,44, effet marginal moyen +17,1 points.
- **En clair :** À profil égal, la formation ajoute environ 17 chances sur 100 d'être en emploi.
- **Population concernée :** Tous.
- **Limite :** La motivation peut encore gonfler ce chiffre.

### D5. Score de propension

Calcul : [D5_score_propension.py](calculs/D5_score_propension.py)

- **Résultat :** Odds ratio pour 6 mois de chômage en plus : 1,68. Support commun [0,04 ; 0,88], 55 personnes en dehors. Après pondération, différences standardisées sous 0,03.
- **En clair :** Un long chômage pousse à s'inscrire ; la pondération rend les groupes comparables.
- **Population concernée :** Tous.
- **Limite :** La motivation n'est pas mesurée : le score ne peut pas l'équilibrer.

![Figure 6](figures/figure_06.png)
![Figure 7](figures/figure_07.png)

**Figures 6 et 7. Lecture :** les distributions se recouvrent largement et, après pondération, toutes les différences standardisées sont proches de zéro.

### D6. La famille des effets moyens

Calcul : [D6_effets_moyens.py](calculs/D6_effets_moyens.py)

En €/mois, avec l'erreur standard entre parenthèses (bootstrap, 200 tirages).

| Effet | Standardisation | Pondération Hájek | Appariement | En clair (Hájek) | Population concernée |
|---|---|---|---|---|---|
| ATE = SATE | 351 (12,6) | 179 (9,8) | 166 (16,8) | Gain moyen si tous suivaient la formation | Les 2 500 personnes |
| ATT | 364 (12,5) | 205 (10,7) | 180 (23,3) | Gain de ceux qui l'ont suivie | Les 912 formés |
| ATU | 343 (13,5) | 164 (14,6) | 158 (22,8) | Gain qu'auraient eu les autres | Les 1 588 non-formés |
| ATO | 357 (12,1) | 190 (6,7) | — | Gain des profils qui hésitent entre les deux | Zone de recouvrement |
| ATM | 358 (12,0) | 192 (7,3) | — | Gain des profils ayant un équivalent en face | Population appariable |

- **Résultat :** ATT entre 180 et 364 €/mois selon la méthode.
- **En clair :** Toutes trouvent un gain, mais pas de la même taille.
- **Population concernée :** Les formés (pour l'ATT).
- **Limite :** Aucune méthode ne corrige un facteur caché ; la standardisation (sans revenus passés) est plus haute.

**Pour comprendre ces effets**

- ATT, ATU et ATE diffèrent car les formés n'ont pas le même profil que les autres.
- ATO et ATM limitent le poids des scores proches de 0 ou 1 et sont plus précis.
- La SATE porte sur nos 2 500 personnes, la PATE sur tous les demandeurs d'emploi, avec plus d'incertitude.
- Pour doubler les places, il faut regarder l'ATU.

![Figure 8](figures/figure_08.png)
![Figure 9](figures/figure_09.png)
![Figure 10](figures/figure_10.png)

**Figures 8 à 10. Lecture :** toutes les barres sont positives et leur hauteur dépend de la prise en compte des revenus passés.

### D7. Double différence et test placebo

Calcul : [D7_double_difference.py](calculs/D7_double_difference.py)

| Groupe | Revenu 2023 | Revenu 2025 | Évolution |
|---|---|---|---|
| Formés | 1 567 € | 1 797 € | +230 € |
| Non-formés | 1 506 € | 1 549 € | +43 € |

- **Résultat :** 187 €/mois (erreur standard 6,2) ; c'est un ATT. Test placebo 2022-2023 : −0,6 €/mois (erreur standard 5,4, p = 0,91). Avec les caractéristiques observées : 187 €/mois (erreur standard 6,2).
- **En clair :** Le revenu des formés a monté nettement plus que celui des autres. Avant la formation, les deux groupes avançaient au même rythme. Si la motivation est stable dans le temps, elle pèse autant en 2023 qu'en 2025 et s'annule par différence.
- **Population concernée :** Les formés.
- **Limite :** Suppose des tendances parallèles (même évolution sans formation) ; le placebo sur une période est un indice, pas une preuve.

![Figure 11](figures/figure_11.png)

**Figure 11. Lecture :** la hausse est bien plus forte chez les formés.

### D8. Hétérogénéité : CATE, GATE et rentabilité

Calcul : [D8_heterogeneite.py](calculs/D8_heterogeneite.py)

**Deux profils**

- **Résultat :** Profil 1 (25 ans, CAP-BEP, 14 mois, ville, 5 ans d'expérience) : 401 € (36 % de 1 125 €). Profil 2 (45 ans, Bac+3 et plus, 3 mois, campagne, 22 ans d'expérience) : 262 € (14 % de 1 933 €). Tous les CATE vont de 241 à 438 €.
- **En clair :** Le jeune peu diplômé gagnerait plus, en euros et en part de revenu.
- **Population concernée :** Deux profils types.
- **Limite :** Montants sans doute trop hauts car les revenus passés ne sont pas pris en compte.

**Par diplôme**

| Diplôme | GATE | Effet ajusté | Double différence | Mois pour couvrir 2 400 € |
|---|---|---|---|---|
| CAP-BEP | 406 € | 403 € | 228 € | 10,5 |
| Bac | 332 € | 341 € | 186 € | 12,9 |
| Bac+2 | 367 € | 366 € | 148 € | 16,2 |
| Bac+3 et plus | 273 € | 266 € | 66 € | 36,4 |

- **Résultat :** Double différence de 228 € (CAP-BEP, 10,5 mois) à 66 € (Bac+3 et plus, 36,4 mois). Règle de ciblage : d'abord CAP-BEP, puis Bac, plutôt en ville (198 € contre 168 €). La durée de chômage change peu le gain (187 € au-delà de 12 mois, 190 € en dessous).
- **En clair :** La formation rapporte plus, et plus vite, aux moins diplômés.
- **Population concernée :** Les formés de chaque diplôme.
- **Limite :** Nous préférons la double différence au GATE (plus sensible à la motivation) ; elle suppose des tendances parallèles et un gain durable.

![Figure 12](figures/figure_12.png)
![Figure 13](figures/figure_13.png)

**Figures 12 et 13. Lecture :** tous les effets individuels estimés sont positifs mais variables ; les CAP-BEP ont l'effet le plus élevé et les Bac+3 et plus le plus faible.

### D9. Synthèse et recommandation

Calcul : [D9_synthese.py](calculs/D9_synthese.py)

| Effet | Méthode | Valeur | Erreur standard | IC 95 % | Hypothèse clé |
|---|---|---|---|---|---|
| Écart brut | Comparaison naïve | 248,1 € | 13,9 | [221 ; 275] | Groupes comparables au départ (faux ici) |
| Effet ajusté | Régression sans revenu 2023 | 357,3 € | 11,5 | [335 ; 380] | Pas de facteur caché |
| Effet ajusté | Régression avec revenu 2023 | 200,0 € | 6,7 | [187 ; 213] | Pas de facteur caché |
| Effet marginal moyen | Logit emploi sans revenu 2023 | 26,4 points | 1,8 | [23 ; 30] | Pas de facteur caché |
| Effet marginal moyen | Logit emploi avec revenu 2023 | 17,1 points | 2,0 | [13 ; 21] | Pas de facteur caché |
| ATE | Standardisation | 350,9 € | 12,6 | [326 ; 376] | Pas de facteur caché |
| ATT | Standardisation | 364,3 € | 12,5 | [340 ; 389] | Pas de facteur caché |
| ATU | Standardisation | 343,2 € | 13,5 | [317 ; 370] | Pas de facteur caché |
| ATO | Standardisation | 356,6 € | 12,1 | [333 ; 380] | Pas de facteur caché |
| ATM | Standardisation | 358,4 € | 12,0 | [335 ; 382] | Pas de facteur caché |
| ATE | Pondération de Hájek | 179,4 € | 9,8 | [160 ; 199] | Pas de facteur caché |
| ATT | Pondération de Hájek | 205,0 € | 10,7 | [184 ; 226] | Pas de facteur caché |
| ATU | Pondération de Hájek | 164,3 € | 14,6 | [136 ; 193] | Pas de facteur caché |
| ATO | Pondération de Hájek | 190,2 € | 6,7 | [177 ; 203] | Pas de facteur caché |
| ATM | Pondération de Hájek | 192,4 € | 7,3 | [178 ; 207] | Pas de facteur caché |
| ATE | Appariement sur ê | 166,1 € | 16,8 | [133 ; 199] | Pas de facteur caché |
| ATT | Appariement sur ê | 179,9 € | 23,3 | [134 ; 226] | Pas de facteur caché |
| ATU | Appariement sur ê | 158,2 € | 22,8 | [114 ; 203] | Pas de facteur caché |
| **ATT (retenu)** | **Double différence 2023-2025** | **187,2 €** | **6,2** | **[175 ; 199]** | **Tendances parallèles** |
| ATT | Double différence avec caractéristiques | 187,2 € | 6,2 | [175 ; 199] | Tendances parallèles |

**L'estimation retenue**

- **Résultat :** ATT = 187 €/mois, IC 95 % [175 ; 199] ; le coût de 2 400 € est couvert en 12,8 mois.
- **En clair :** C'est le chiffre le plus crédible, car il élimine une motivation stable.
- **Population concernée :** Les personnes formées en 2024.
- **Limite :** Un an de recul ; tendances parallèles non prouvées ; le gain va à la personne, pas à la région.

> **Recommandation au conseil régional.** La formation est efficace (environ 187 €/mois pour les formés, ordre de grandeur confirmé par la pondération à 205 € et l'appariement à 180 €). Il ne faut pas doubler les places d'un seul coup, car le gain estimé sur les nouveaux publics (ATU) est plus faible (158 à 164 €). Nous conseillons d'augmenter les places par étapes, en priorité pour les CAP-BEP et les Bac, surtout en ville, et d'évaluer chaque étape (idéalement avec un tirage au sort entre candidats), en gardant à l'esprit les trois limites : une seule année observée après la formation, l'hypothèse non prouvée de tendances parallèles et la non-identification de l'ATU par la double différence.
