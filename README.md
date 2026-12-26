# ep-hitter-adaptability

**Is pitch-to-pitch velocity adaptability a repeatable hitting skill? With Statcast, no. A hitter's whiff% repeats (r ≈ 0.75 year to year); how much worse he does after a big velocity change does not (r ≈ 0).**

*Español abajo.*

![Reliability of whiff% vs the adaptation cost](figures/adaptability_reliability.png)

This is a research note on a project that was stopped on purpose. The plan was a Hitter Adaptability Index with six dimensions, scouting reports, a dashboard and training recommendations. Before building any of it, a pilot tested the one thing all of it depends on: whether the skill can be measured at all. It failed the bar set before the run, so nothing was built on top of it.

## Decision question
Can a club measure, from public pitch tracking, which hitters adapt better to changes in velocity from one pitch to the next, and use that for scouting or player development?

## Measure
- **Adaptation cost** = whiff rate on swings after a big velocity change, minus whiff rate on swings at the same pitch class after a pitch of similar speed (within 3 mph), same hitter.
- Two cases: offspeed after a pitch 8+ mph faster, and fastballs (four-seam, sinker) after a pitch 8+ mph slower.
- Only transitions inside the same plate appearance.

## Results
| | Offspeed after a faster pitch | Fastball after a slower pitch |
|:--|--:|--:|
| **Adaptation cost, year to year** (pre-set bar r ≥ 0.30) | r = 0.09 (0.02 to 0.17), 652 pairs | r = −0.02 (−0.09 to 0.05), 668 pairs |
| Adaptation cost, two halves of the same season | r = 0.00 (1,093 hitter-seasons) | r = 0.00 (1,117) |
| Same, only hitters with 60+ swings per condition per half | r = 0.03 (317) | r = 0.00 (342) |
| Plain whiff%, same hitters and same number of swings (median 48–50) | r = 0.53 | r = 0.51 |
| Plain whiff%, year to year | r = 0.77 | r = 0.75 |
| Share of the cost's spread across hitters that is real (not sampling noise) | 4% | 10% |
| **Decision** | **NO-GO** | **NO-GO** |

What the checks rule out:
- **"It needs more data."** Among hitters with the most exposure, the correlation is still about 0.
- **"A difference of two rates is noisier."** With the same hitters and the same number of swings, plain whiff% is clearly a skill (r ≈ 0.5) and the adaptation cost is not (r ≈ 0).
- **"Shrinkage would reveal it."** The observed spread of the cost across hitters (6.2 points) is almost all sampling noise (6.1 points). Shrinkage would pull every hitter to the league average.

League level (descriptive): hitters whiffed *less* on offspeed after a much faster pitch (28.7%) than after a similar-speed one (31.9%). `INTERPRETATION`: pitchers choose when to change speeds, and offspeed-after-offspeed is common in put-away counts, so this is not a clean adaptation effect.

## Conclusion
Measured from Statcast as a difference in whiff%, adaptation to velocity changes is not a stable individual skill. This does not show that perceptual or motor adaptation does not exist; it shows that public pitch-by-pitch outcomes cannot measure it per hitter. A club should not build scouting reports or training plans on this metric. Movement and sequence versions were not tested; they rest on the same idea and would need their own reason to try.

## Method notes
- Data: pitch-level Statcast, regular season 2023–2026 (2.86 million pitches), from the files built in [`ep-pitcher-workload`](https://github.com/ejimenezperformance/ep-pitcher-workload).
- The decision rule is in [PREREGISTRATION.md](PREREGISTRATION.md), written before the pilot. The four checks were added after the NO-GO and run once each.
- Year-to-year CIs: bootstrap over hitters. Minimums: 30 swings per condition per half (split-half), 60 per season (year to year).
- Tests: on synthetic hitters, the check finds a built-in skill (split-half r > 0.35) and returns about 0 when there is none.

### Limitations
- Count and location are not controlled (not in the stored files). They affect both conditions for every hitter, so they cannot create or hide a hitter-specific skill, but they do affect the league-level difference.
- Whiff on swings is one outcome. Contact quality and chase were not tested.

## Reproduce
```bash
pip install pandas numpy pyarrow matplotlib pytest
# needs ep-pitcher-workload/data/raw/pitches_*.parquet next to this folder (python src/pull_pitches.py there)
python src/adaptability.py
python src/figure.py
pytest -q tests
```

---

# Español

**¿La adaptación a los cambios de velocidad entre lanzamientos es una habilidad que se repite? Con Statcast, no. El whiff% de un bateador se repite (r ≈ 0.75 de un año a otro); cuánto peor rinde después de un cambio grande de velocidad, no (r ≈ 0).**

Es una nota de investigación sobre un proyecto que se detuvo a propósito. El plan era un índice de adaptabilidad con seis dimensiones, reportes de scouting, un dashboard y recomendaciones de entrenamiento. Antes de construir nada, un piloto probó lo único de lo que todo eso depende: si la habilidad se puede medir. No pasó el umbral fijado antes de correrlo, así que no se construyó nada encima.

## Resultados
- **Costo de adaptación de un año a otro:** r = 0.09 (cambio después de recta) y −0.02 (recta después de cambio). El umbral era 0.30. **NO-GO.**
- **Dentro de la misma temporada:** r = 0.00 en los dos casos, incluso con los bateadores con más swings.
- **El whiff% normal, con los mismos bateadores y la misma cantidad de swings:** r ≈ 0.5. Los datos sí detectan habilidades reales; esta no lo es.
- **Solo entre el 4% y el 10%** de la variación del costo entre bateadores es real; el resto es azar. El shrinkage los llevaría a todos al promedio.

## Conclusión
Medida con Statcast como diferencia de whiff%, la adaptación a cambios de velocidad no es una habilidad individual estable. Eso no demuestra que la adaptación perceptiva o motora no exista; demuestra que los resultados públicos lanzamiento por lanzamiento no la pueden medir por bateador. Un equipo no debería construir reportes de scouting ni planes de entrenamiento sobre esta métrica.

Primero la evidencia, después la métrica y al final la aplicación.

---
Emerson Jimenez · Emerson Performance · [ejimenezperformance.github.io](https://ejimenezperformance.github.io)
