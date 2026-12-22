# Météo-France's climate sheets: two texts that contradict each other

**What is taken.** Twenty-four figures: for each month, the days with a gust of 16 m/s (31 knots) or
more and of 28 m/s (54 knots) or more at Ouessant-Stiff, the station on Ushant. They stand as the
sheet gives them in `data/weather/climatology.yaml` (`ushant_gust31_days`, `ushant_gust54_days`).
Nothing in play reads them: the game's weather is checked against them
(`tools/climatology_check.py`).

**The sheet.** Météo-France, *Fiche climatologique, Statistiques 1991-2020 et records*,
Ouessant-Stiff (29), station 29155005, the edition of 6 June 2025 ("Edité le : 06/06/2025"). Its
winds are of 1995 to 2020, as it says at its end. Read 2026-12-22 at
https://donneespubliques.meteofrance.fr/FichesClim/FICHECLIM_29155005.pdf; all twenty-four figures
are the same.

**1. The sheet's own foot,** on both of its pages (read there, 2026-12-22):

> N.B.: La vente, redistribution ou rediffusion des informations reçues en l'état ou sous forme de
> produits dérivés est strictement interdite sans l'accord de METEO-FRANCE

(Sale, redistribution or passing on of the information received, as it stands or in the form of
derived products, is strictly forbidden without Météo-France's agreement.)

**2. Météo-France's own record of the same sheets** on the French state's open data site,
"Fiches climatologiques", https://www.data.gouv.fr/datasets/fiches-climatologiques (read
2026-12-22). Its page's own fields:

> - Producteur: "Météo-France"
> - Licence: "Licence Ouverte / Open Licence version 2.0"
> - Dernière mise à jour: "6 décembre 2026"

The record was opened on 13 June 2025 and lists this station's sheet among its files. The licence's
text is in `licence-ouverte-2.0.md`: it allows reuse where the source and the date of its last
update are named.

**They contradict each other.** The first forbids what the second allows, and the copy of the sheet
published under the second still carries the first at its foot. No leave of Météo-France's is
recorded here. The owner's word, 2026-12-22: "For meteo-france's figures, we keep them, and state
the contradiction with the credit."

**The dates.** 6 June 2025 is the date of the edition the figures are from. 6 December 2026 is the
date of the record's last update when it was read, and of the edition it then held. That edition
gives other figures for the same days and the same years: January has 22.0 days with a gust of 31
knots, where the edition of 6 June 2025 has 23.6.

**Where a player reads it.** The credit, its licence, both dates and the contradiction are on the
credits tab of the game's harbour and in the download's notice (`LICENCES.txt`).
