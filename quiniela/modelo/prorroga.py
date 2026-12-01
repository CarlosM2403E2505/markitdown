"""1X2 de La Quiniela en partidos que pueden ir a prórroga (Copa a partido único, eliminatorias).

Norma de SELAE: cuenta el resultado «obtenido en el terreno de juego en el momento en que el árbitro
lo dé por finalizado», CON prórroga y SIN la tanda de penaltis. Por tanto:
  1 / 2 = gana en 90' o en la prórroga;  X = empate al final de los 120'.
Modelo: Poisson en 90' (λ local, μ visitante, con el factor de empates de la competición) y, si hay
empate, prórroga de 30' con λ/3 y μ/3 (Poisson independiente, por defecto con un 10 % menos de goles
por el cansancio). El Pleno al 15 también incluye la prórroga.
Uso: from prorroga import uno_x_dos_120; p = uno_x_dos_120(lam, mu, factor_x=1.08)"""
import numpy as np
from scipy.stats import poisson

G = np.arange(11)


def _matriz(l, u, factor_x=1.0):
    M = np.outer(poisson.pmf(G, l), poisson.pmf(G, u))
    M[np.diag_indices_from(M)] *= factor_x
    return M / M.sum()


def uno_x_dos_120(lam, mu, factor_x=1.0, ritmo_prorroga=0.9):
    """[P1, PX, P2] con prórroga incluida (sin penaltis)."""
    M = _matriz(lam, mu, factor_x)
    i, j = np.indices(M.shape)
    p1, px90, p2 = M[i > j].sum(), M[i == j].sum(), M[i < j].sum()
    E = _matriz(lam * ritmo_prorroga / 3, mu * ritmo_prorroga / 3)
    e1, ex, e2 = E[i > j].sum(), E[i == j].sum(), E[i < j].sum()
    return [p1 + px90 * e1, px90 * ex, p2 + px90 * e2]
