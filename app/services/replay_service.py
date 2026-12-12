"""Ordonnanceur non bloquant d’un replay et interface causale vers le moteur."""

from dataclasses import dataclass
from time import monotonic

from models.decision_engine import Decision, Incident
from models.phase03_features import METRICS


SPEEDS = (1, 2, 5, 10)


@dataclass(frozen=True)
class ReplaySnapshot:
    """Données d’affichage figées après le dernier tick."""

    first: int
    last: int
    running: bool
    horizon: int
    threshold: float
    journal: tuple[Decision, ...]
    incidents: tuple[Incident, ...]
    measurements: tuple[tuple[str, float], ...]
    history: tuple[tuple[int, float], ...]
    elapsed: float | None

    @property
    def current(self):
        return self.journal[-1] if self.journal else None

    @property
    def count(self):
        return len(self.journal)

    @property
    def total(self):
        return self.last - self.first + 1


class ReplaySession:
    """Instance mutable propre à une session Streamlit."""

    def __init__(self, engine, first, last, interval_seconds=1.0):
        if first > last or interval_seconds <= 0:
            raise ValueError("Les bornes et la cadence du replay doivent être valides.")
        self.engine = engine
        self.first = first
        self.last = last
        self.interval = interval_seconds
        self.speed = 1
        self.reset()

    def reset(self):
        self.engine.reset()
        self.cursor = self.first - 1
        self.running = False
        self.deadline = None
        self._starting = False

    @property
    def count(self):
        return self.cursor - self.first + 1

    @property
    def total(self):
        return self.last - self.first + 1

    @property
    def finished(self):
        return self.cursor == self.last

    def resume(self, now=None):
        if not self.finished and not self.running:
            self.running = True
            self.deadline = monotonic() if now is None else now
            self._starting = True

    def pause(self):
        self.running = False
        self.deadline = None
        self._starting = False

    def set_speed(self, speed, now=None):
        if speed not in SPEEDS:
            raise ValueError("Vitesse non prise en charge.")
        if speed != self.speed:
            self.speed = speed
            if self.running:
                self.deadline = (monotonic() if now is None else now) + self.interval / speed

    def step(self, data):
        if self.finished:
            return None
        rank = self.cursor + 1
        first = max(0, rank + 1 - self.engine.policy.historique_releves)
        decision = self.engine.decide(data.iloc[first:rank + 1], origin_rank=rank)
        self.cursor = rank
        if self.finished:
            self.pause()
        return decision

    def tick(self, data, now=None):
        """Traiter un lot borné d’instants dus, sans attente bloquante."""
        if not self.running:
            return ()
        today = monotonic() if now is None else now
        if self._starting and today >= self.deadline:
            # La première image après une reprise avance d’un rang, même si
            # le rerun initial a duré longtemps. La cadence repart de ce tick.
            self._starting = False
            self.deadline = today + self.interval / self.speed
            return (self.step(data),)
        decisions = []
        while self.running and today >= self.deadline and len(decisions) < 10:
            self.deadline += self.interval / self.speed
            decisions.append(self.step(data))
        return tuple(decisions)

    def seek(self, data, rank):
        """Reconstruire depuis le début afin de conserver les incidents exacts."""
        if not self.first <= rank <= self.last:
            raise ValueError("Origine hors du bloc de replay.")
        self.reset()
        while self.cursor < rank:
            self.step(data)

    def snapshot(self, data):
        """Lier journal, état, mesures et graphique au rang réellement décidé."""
        journal = self.engine.journal()
        measurements, history, elapsed = (), (), None
        if journal:
            rank = journal[-1].rang_origine
            if rank != self.cursor or len(journal) != self.count:
                raise RuntimeError("Le curseur et le journal de la session sont désynchronisés.")
            row = data.iloc[rank]
            measurements = tuple((key, float(row[key])) for key in METRICS)
            elapsed = float(row["elapsed_seconds"])
            left = max(0, self.first + 1 - self.engine.policy.historique_releves, rank - 65)
            history = tuple(zip(range(left, rank + 1), map(float, data["prb_ul"].iloc[left:rank + 1])))
        return ReplaySnapshot(self.first, self.last, self.running, self.engine.policy.horizon_releves,
                              self.engine.policy.seuil_radio, journal, self.engine.incidents(),
                              measurements, history, elapsed)
