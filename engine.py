# -*- coding: utf-8 -*-
"""Рушій вгадування у стилі Akinator — векторизований через NumPy.

Усі ознаки ігор зберігаються в одній матриці T (ігри × питання), тож оновлення
ваг і вибір питання — це операції над масивами. Завдяки цьому навіть десятки
тисяч ігор обробляються миттєво.

Логіка та сама:
  * у кожної гри є «вага» — ймовірність, що загадали саме її;
  * після відповіді ваги перераховуються за Баєсом (векторно);
  * наступне питання — те, що найкраще ділить кандидатів навпіл;
  * коли лишається кілька «підозрюваних» — питання розрізняють саме їх;
  * джин вгадує, щойно стає впевненим (адаптивна к-ть питань).
"""

import numpy as np

from questions import QUESTIONS

YES = 1.0
PROBABLY_YES = 0.75
DONT_KNOW = 0.5
PROBABLY_NO = 0.25
NO = 0.0
UNKNOWN_TRAIT = 0.5
NARROW_K = 6


class AkinatorEngine:
    def __init__(self, games, questions=QUESTIONS,
                 confidence_threshold=0.80, min_questions=2, narrow_k=NARROW_K):
        self.games = games
        self.questions = questions
        self.confidence_threshold = confidence_threshold
        self.min_questions = min_questions
        self.narrow_k = narrow_k
        self.max_questions = len(questions)
        self.qkeys = [q["key"] for q in questions]
        self.qindex = {k: i for i, k in enumerate(self.qkeys)}
        self.T = self._build_matrix()
        self.reset()

    # ------------------------------------------------------- матриця ознак
    def _build_matrix(self):
        n, q = len(self.games), len(self.qkeys)
        mat = np.full((n, q), UNKNOWN_TRAIT, dtype=np.float64)
        for i, game in enumerate(self.games):
            tr = game["traits"]
            for j, key in enumerate(self.qkeys):
                v = tr.get(key)
                if v is not None:
                    mat[i, j] = v
        return mat

    def reset(self):
        n = len(self.games)
        if self.T.shape[0] != n:          # база змінилась (навчання) — перебудувати
            self.T = self._build_matrix()
        self.weights = np.full(n, 1.0 / n) if n else np.zeros(0)
        self.asked = {}
        self.history = []
        self.rejected_mask = np.zeros(n, dtype=bool)
        self.last_guess_index = None
        self._momentum = 0.0

    # ------------------------------------------------------- вибір питання
    def available_questions(self):
        return [q for q in self.questions if q["key"] not in self.asked]

    def _avail_cols(self):
        return [self.qindex[q["key"]] for q in self.questions
                if q["key"] not in self.asked]

    def _candidate_weights(self):
        """Ваги для вибору питання: у фазі звуження — лише топ-K, інакше всі."""
        w = self.weights
        if w.size == 0:
            return w
        if self.is_narrowing():
            k = min(self.narrow_k, w.size)
            idx = np.argpartition(w, -k)[-k:]
            cw = np.zeros_like(w)
            cw[idx] = w[idx]
            return cw
        return w

    def _best_question_split(self):
        cols = self._avail_cols()
        if not cols:
            return None, 0.5
        w = self._candidate_weights()
        s = w.sum()
        if s <= 0:
            return None, 0.5
        cols_arr = np.array(cols)
        splits = (w @ self.T[:, cols_arr]) / s        # очікуване значення ознаки
        k = int(np.argmin(np.abs(splits - 0.5)))      # найближче до 0.5 = найкраще
        return self.questions[cols_arr[k]], float(splits[k])

    def next_question(self):
        if self.candidates_count() == 0:
            return None
        return self._best_question_split()[0]

    # ----------------------------------------------------------- відповіді
    def answer(self, key, value):
        self.history.append((self.weights.copy(), dict(self.asked), self._momentum))
        old = self.confidence()
        self.asked[key] = value
        j = self.qindex[key]
        like = 0.05 + 0.9 * (1.0 - np.abs(self.T[:, j] - value))   # правдоподібність
        self.weights = self.weights * like
        self._normalize()
        self._momentum = self.confidence() - old

    def _normalize(self):
        if self.weights.size == 0:
            return
        self.weights[self.rejected_mask] = 0.0
        s = self.weights.sum()
        if s > 0:
            self.weights = self.weights / s

    def can_undo(self):
        return len(self.history) > 0

    def undo(self):
        if not self.history:
            return
        self.weights, self.asked, self._momentum = self.history.pop()

    # ------------------------------------------------- рейтинг / близькість
    def top_game(self):
        if self.weights.size == 0:
            return None, 0.0
        if not self.weights.any():
            active = np.where(~self.rejected_mask)[0]
            if active.size == 0:
                return None, 0.0
            return int(active[0]), 0.0
        i = int(np.argmax(self.weights))
        return i, float(self.weights[i])

    def confidence(self):
        return float(self.weights.max()) if self.weights.size else 0.0

    def momentum(self):
        return self._momentum

    def _top2(self):
        w = self.weights
        if w.size == 0:
            return 0.0, 0.0
        if w.size == 1:
            return float(w[0]), 0.0
        part = np.partition(w, -2)
        return float(part[-1]), float(part[-2])

    def runner_up_gap(self):
        top, second = self._top2()
        return top - second

    def effective_candidates(self, rel=0.10, floor=0.01):
        w = self.weights
        if w.size == 0:
            return 0
        top = w.max()
        if top <= 0:
            return int((~self.rejected_mask).sum())
        thr = max(floor, top * rel)
        return int((w >= thr).sum())

    def is_narrowing(self, k=None):
        k = k if k is not None else self.narrow_k
        return self.effective_candidates() <= k

    def ranked(self):
        order = np.argsort(self.weights)[::-1]
        return [(int(i), float(self.weights[i])) for i in order
                if not self.rejected_mask[i]]

    # ------------------------------------------------------------ здогад
    def should_guess(self):
        if self.weights.size == 0:
            return False
        asked = len(self.asked)
        if not self.available_questions():
            return True
        if asked >= self.max_questions:
            return True
        if asked < self.min_questions:
            return False
        top, second = self._top2()
        if top >= self.confidence_threshold:
            return True
        if top >= 0.55 and top >= 4.0 * second:
            return True
        _, split = self._best_question_split()
        if abs(split - 0.5) > 0.40 and top >= 0.45:
            return True
        return False

    def make_guess(self):
        i, p = self.top_game()
        self.last_guess_index = i
        return (self.games[i] if i is not None else None), p

    def reject_guess(self):
        if self.last_guess_index is not None:
            self.rejected_mask[self.last_guess_index] = True
            self.weights[self.last_guess_index] = 0.0
            self._normalize()
            self.last_guess_index = None

    def no_candidates_left(self):
        return int((~self.rejected_mask).sum()) == 0

    def candidates_count(self):
        return int((~self.rejected_mask).sum())

    # ------------------------------------------------------------ навчання
    def traits_from_session(self):
        return dict(self.asked)
